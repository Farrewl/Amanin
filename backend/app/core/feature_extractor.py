"""
feature_extractor.py
---------------------
Ekstraksi fitur dari sebuah URL untuk keperluan klasifikasi phishing.

Modul ini murni lexical/structural (tidak melakukan request HTTP ke URL
target itu sendiri). Ini disengaja: sebuah backend deteksi phishing yang
secara otomatis melakukan fetch ke URL yang dikirim publik adalah vektor
SSRF (Server-Side Request Forgery). Satu-satunya panggilan jaringan keluar
adalah lookup WHOIS opsional untuk umur domain, dan itu pun dibungkus
try/except + timeout supaya tidak pernah membuat API hang atau crash.

22 fitur diekstrak, melebihi target "16+ fitur" pada spesifikasi awal.
"""

from __future__ import annotations

import concurrent.futures
import math
import re
import socket
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import List
from urllib.parse import urlparse

try:
    import whois  # dari paket `python-whois`

    _WHOIS_AVAILABLE = True
except ImportError:  # pragma: no cover - defensif jika dependency belum terpasang
    _WHOIS_AVAILABLE = False


# ---------------------------------------------------------------------------
# Referensi statis
# ---------------------------------------------------------------------------

SHORTENER_DOMAINS = {
    "bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "is.gd", "buff.ly",
    "adf.ly", "shorte.st", "cutt.ly", "rebrand.ly", "tiny.cc", "bl.ink",
    "shorturl.at", "s.id", "v.gd", "rb.gy", "lnkd.in",
}

SUSPICIOUS_TLDS = {
    "tk", "ml", "ga", "cf", "gq", "xyz", "top", "click", "work", "loan",
    "cam", "rest", "quest", "gdn", "surge", "monster",
}

SUSPICIOUS_WORDS = [
    "secure", "verify", "account", "update", "login", "bank", "confirm",
    "signin", "webscr", "password", "suspend", "urgent", "wallet",
    "invoice", "unlock", "billing",
]

IPV4_RE = re.compile(r"^(\d{1,3}\.){3}\d{1,3}$")

# Urutan ini WAJIB sama antara training (train_model.py) dan inference
# (ml_classifier.py) karena model membaca fitur sebagai vector numerik biasa.
FEATURE_ORDER: List[str] = [
    "url_length", "hostname_length", "path_length", "query_length",
    "count_at", "count_question", "count_dash", "count_equal", "count_dot",
    "count_double_slash", "count_percent", "count_www", "has_ip",
    "has_shortener", "has_https", "subdomain_count", "shannon_entropy",
    "digit_ratio", "has_port", "domain_age_days", "suspicious_word_count",
    "suspicious_tld",
]


@dataclass
class URLFeatures:
    url_length: int
    hostname_length: int
    path_length: int
    query_length: int
    count_at: int
    count_question: int
    count_dash: int
    count_equal: int
    count_dot: int
    count_double_slash: int
    count_percent: int
    count_www: int
    has_ip: int
    has_shortener: int
    has_https: int
    subdomain_count: int
    shannon_entropy: float
    digit_ratio: float
    has_port: int
    domain_age_days: int  # -1 berarti tidak diketahui / lookup gagal
    suspicious_word_count: int
    suspicious_tld: int

    def to_vector(self) -> List[float]:
        return [float(getattr(self, name)) for name in FEATURE_ORDER]


# ---------------------------------------------------------------------------
# Helper internal
# ---------------------------------------------------------------------------

def _shannon_entropy(s: str) -> float:
    if not s:
        return 0.0
    freq: dict[str, int] = {}
    for ch in s:
        freq[ch] = freq.get(ch, 0) + 1
    length = len(s)
    return -sum((c / length) * math.log2(c / length) for c in freq.values())


def _is_ip_host(hostname: str) -> bool:
    if not hostname:
        return False
    host = hostname.strip("[]")
    return bool(IPV4_RE.match(host)) or host.count(":") >= 2


def _registrable_domain(hostname: str) -> str:
    """Heuristik sederhana tanpa Public Suffix List.

    Tidak menangani TLD majemuk (mis. .co.uk) dengan sempurna — cukup untuk
    fitur ML, tapi untuk parsing domain yang presisi di produksi gunakan
    library seperti `tldextract` (butuh akses jaringan ke publicsuffix.org
    yang tidak tersedia di sandbox ini, sehingga sengaja tidak dipakai).
    """
    parts = hostname.split(".")
    if len(parts) <= 2:
        return hostname
    return ".".join(parts[-2:])


def _subdomain_count(hostname: str) -> int:
    if _is_ip_host(hostname) or not hostname:
        return 0
    parts = hostname.split(".")
    return max(0, len(parts) - 2)


def _whois_lookup(hostname: str) -> int:
    """Blocking WHOIS call, meant to run inside a worker thread only."""
    w = whois.whois(hostname)
    created = w.creation_date
    if isinstance(created, list):
        created = created[0] if created else None
    if created is None:
        return -1
    if created.tzinfo is None:
        created = created.replace(tzinfo=timezone.utc)
    age = (datetime.now(timezone.utc) - created).days
    return max(age, 0)


def _domain_age_days(hostname: str, timeout: float = 2.5) -> int:
    """Best-effort WHOIS lookup. Mengembalikan -1 jika tidak tersedia.

    Kenapa thread + future.result(timeout=...) alih-alih
    socket.setdefaulttimeout() saja: setdefaulttimeout hanya efektif kalau
    koneksi DITOLAK secara aktif. Kalau sebuah firewall/egress proxy justru
    men-DROP paket diam-diam (persis perilaku sandbox ini terhadap server
    WHOIS di luar allowlist-nya), socket connect() bisa menggantung sampai
    puluhan detik mengikuti TCP retry OS, jauh melewati timeout yang kita
    minta. Menjalankan lookup di thread terpisah dan membatasi
    `future.result(timeout=...)` memastikan pemanggil ini SELALU kembali
    tepat waktu, apa pun yang terjadi pada thread di baliknya.

    Di lingkungan dengan egress jaringan terbatas, lookup akan selalu
    fallback ke -1 — model memperlakukan ini sebagai "tidak diketahui",
    bukan sebagai red flag otomatis.
    """
    if not _WHOIS_AVAILABLE or _is_ip_host(hostname) or not hostname:
        return -1

    executor = concurrent.futures.ThreadPoolExecutor(max_workers=1)
    try:
        future = executor.submit(_whois_lookup, hostname)
        return future.result(timeout=timeout)
    except Exception:
        return -1
    finally:
        # wait=False: kalau thread masih menggantung di socket call, jangan
        # ikut menunggunya di sini — biarkan mati sendiri di background.
        executor.shutdown(wait=False)


# ---------------------------------------------------------------------------
# API publik
# ---------------------------------------------------------------------------

def extract_features(url: str, *, lookup_whois: bool = True) -> URLFeatures:
    """Ekstrak seluruh fitur untuk satu URL.

    Raises:
        ValueError: jika URL tidak dapat di-parse sama sekali.
    """
    normalized = (url or "").strip()
    if not normalized:
        raise ValueError("URL kosong")
    if "://" not in normalized:
        normalized = "http://" + normalized

    parsed = urlparse(normalized)
    hostname = (parsed.hostname or "").lower()
    if not hostname:
        raise ValueError(f"Tidak dapat menemukan hostname pada URL: {url!r}")

    path = parsed.path or ""
    query = parsed.query or ""

    scheme_prefix = f"{parsed.scheme}://"
    rest = normalized[len(scheme_prefix):] if normalized.startswith(scheme_prefix) else normalized

    try:
        has_port = int(parsed.port is not None)
    except ValueError:
        # Port malformed (mis. non-numerik) — anggap sebagai sinyal mencurigakan.
        has_port = 1

    digits = sum(ch.isdigit() for ch in hostname)
    tld = hostname.split(".")[-1] if "." in hostname else ""

    return URLFeatures(
        url_length=len(normalized),
        hostname_length=len(hostname),
        path_length=len(path),
        query_length=len(query),
        count_at=normalized.count("@"),
        count_question=normalized.count("?"),
        count_dash=normalized.count("-"),
        count_equal=normalized.count("="),
        count_dot=normalized.count("."),
        count_double_slash=rest.count("//"),
        count_percent=normalized.count("%"),
        count_www=normalized.count("www"),
        has_ip=int(_is_ip_host(hostname)),
        has_shortener=int(_registrable_domain(hostname) in SHORTENER_DOMAINS),
        has_https=int(parsed.scheme == "https"),
        subdomain_count=_subdomain_count(hostname),
        shannon_entropy=round(_shannon_entropy(normalized), 4),
        digit_ratio=round(digits / len(hostname), 4) if hostname else 0.0,
        has_port=has_port,
        domain_age_days=_domain_age_days(hostname) if lookup_whois else -1,
        suspicious_word_count=sum(w in normalized.lower() for w in SUSPICIOUS_WORDS),
        suspicious_tld=int(tld in SUSPICIOUS_TLDS),
    )
