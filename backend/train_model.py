"""
train_model.py
---------------
Melatih RandomForestClassifier untuk deteksi URL phishing dan meng-export
ke app/models/phishing_model.pkl.

PENTING — baca ini sebelum deploy ke production:
Roadmap asli menyebut dataset dari PhishTank & Kaggle. Sandbox tempat kode
ini ditulis tidak punya akses jaringan ke domain tersebut (hanya
pypi/npm/github yang di-whitelist), sehingga script ini men-generate
dataset SINTETIS berbasis aturan heuristik (bukan data phishing asli) agar
seluruh pipeline (extractor -> training -> model.pkl -> API) tetap bisa
didemonstrasikan end-to-end. Ini setara dengan opsi "model dummy" yang
disebutkan di Prompt 1.

Untuk hasil yang benar-benar akurat di dunia nyata:
1. Download dataset asli, misalnya:
   - https://www.kaggle.com/datasets (cari "phishing url dataset")
   - https://phishtank.org/developer_info.php (feed URL phishing terverifikasi)
2. Susun jadi CSV dua kolom: url, label (1 = phishing, 0 = aman).
3. Ganti fungsi `build_dataset()` di bawah ini agar membaca CSV tersebut
   lalu memanggil `extract_features()` per baris — sisanya (training,
   evaluasi, export) tidak perlu diubah.

Jalankan dari folder backend/:
    python train_model.py
"""

from __future__ import annotations

import random
import string
import sys
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).parent))

from app.core.feature_extractor import extract_features  # noqa: E402

RANDOM_SEED = 42
random.seed(RANDOM_SEED)

SAFE_DOMAINS = [
    "google.com", "github.com", "wikipedia.org", "amazon.com", "microsoft.com",
    "apple.com", "stackoverflow.com", "python.org", "mozilla.org", "cloudflare.com",
    "nytimes.com", "bbc.com", "spotify.com", "netflix.com", "linkedin.com",
    "reddit.com", "dropbox.com", "shopify.com", "adobe.com", "salesforce.com",
    "detik.com", "kompas.com", "tokopedia.com", "gojek.com", "bri.co.id",
    "bca.co.id", "kemenkeu.go.id", "ui.ac.id", "itb.ac.id", "telkomsel.com",
]

SHORTENERS = [
    "bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "is.gd", "buff.ly",
    "adf.ly", "cutt.ly", "rebrand.ly",
]

SUSPICIOUS_TLDS = ["tk", "ml", "ga", "cf", "gq", "xyz", "top", "click", "work", "loan"]

SUSPICIOUS_WORDS = [
    "secure", "verify", "account", "update", "login", "bank", "confirm",
    "signin", "webscr", "password", "suspend", "urgent", "wallet", "invoice",
]

BRAND_LOOKALIKES = [
    "paypal", "amazon", "netflix", "bankbca", "bri-bank", "instagram",
    "facebook-login", "apple-id", "microsoft-support", "gojek-driver",
]


def _rand_str(n: int, alphabet: str = string.ascii_lowercase + string.digits) -> str:
    return "".join(random.choices(alphabet, k=n))


def _rand_ip() -> str:
    return ".".join(str(random.randint(1, 254)) for _ in range(4))


def _rand_path() -> str:
    depth = random.randint(0, 3)
    return "/" + "/".join(_rand_str(random.randint(3, 9)) for _ in range(depth))


def generate_safe_url() -> str:
    domain = random.choice(SAFE_DOMAINS)
    sub = "www." if random.random() < 0.7 else ""
    query = ""
    if random.random() < 0.3:
        query = "?" + "&".join(f"{_rand_str(4)}={_rand_str(5)}" for _ in range(random.randint(1, 2)))
    return f"https://{sub}{domain}{_rand_path()}{query}"


def generate_phishing_url() -> str:
    strategy = random.choice([
        "ip", "shortener", "suspicious_tld", "at_symbol",
        "subdomain_flood", "brand_lookalike", "no_https_plus_words",
    ])

    if strategy == "ip":
        return f"http://{_rand_ip()}/{random.choice(BRAND_LOOKALIKES)}/{_rand_str(6)}"

    if strategy == "shortener":
        return f"http://{random.choice(SHORTENERS)}/{_rand_str(7)}"

    if strategy == "suspicious_tld":
        brand = random.choice(BRAND_LOOKALIKES)
        tld = random.choice(SUSPICIOUS_TLDS)
        return f"http://{brand}-{_rand_str(4)}.{tld}/{random.choice(SUSPICIOUS_WORDS)}"

    if strategy == "at_symbol":
        real_domain = random.choice(SAFE_DOMAINS)
        return f"http://{real_domain}@{_rand_ip()}/{_rand_str(6)}"

    if strategy == "subdomain_flood":
        subs = ".".join(_rand_str(5) for _ in range(random.randint(3, 5)))
        brand = random.choice(BRAND_LOOKALIKES)
        return f"http://{subs}.{brand}.{_rand_str(6)}.com/{_rand_str(4)}"

    if strategy == "brand_lookalike":
        brand = random.choice(BRAND_LOOKALIKES)
        return f"http://{brand}-{_rand_str(3)}-{_rand_str(3)}.{random.choice(SUSPICIOUS_TLDS)}"

    # no_https_plus_words
    words = "-".join(random.sample(SUSPICIOUS_WORDS, k=2))
    return f"http://{_rand_str(8)}-{words}.{random.choice(['info', 'biz', 'top'])}/{_rand_str(5)}.php?id={_rand_str(10)}"


def build_dataset(n_per_class: int = 2200) -> tuple[list[str], list[int]]:
    urls: list[str] = []
    labels: list[int] = []
    for _ in range(n_per_class):
        urls.append(generate_safe_url())
        labels.append(0)
    for _ in range(n_per_class):
        urls.append(generate_phishing_url())
        labels.append(1)
    return urls, labels


def main() -> None:
    print("[1/4] Men-generate dataset sintetis (heuristik) ...")
    urls, labels = build_dataset()
    print(f"      -> {len(urls)} sampel ({labels.count(0)} aman / {labels.count(1)} phishing)")

    print("[2/4] Mengekstrak fitur dari setiap URL ...")
    X = []
    y = []
    for url, label in zip(urls, labels):
        try:
            # lookup_whois=False saat training: kita tidak ingin training
            # bergantung pada ribuan lookup WHOIS live (lambat & butuh
            # jaringan). Semua sampel mendapat domain_age_days = -1, jadi
            # fitur ini secara efektif netral pada model yang dihasilkan
            # sampai kamu retrain dengan lookup_whois=True di lingkungan
            # yang punya akses WHOIS.
            feats = extract_features(url, lookup_whois=False)
        except ValueError:
            continue
        X.append(feats.to_vector())
        y.append(label)

    X = np.array(X)
    y = np.array(y)

    print("[3/4] Melatih RandomForestClassifier ...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_SEED, stratify=y
    )
    model = RandomForestClassifier(
        n_estimators=250,
        max_depth=14,
        min_samples_leaf=2,
        random_state=RANDOM_SEED,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"      -> Akurasi pada test set (data sintetis): {acc * 100:.2f}%")
    print(classification_report(y_test, y_pred, target_names=["SAFE", "PHISHING"]))

    print("[4/4] Menyimpan model ke app/models/phishing_model.pkl ...")
    out_path = Path(__file__).parent / "app" / "models" / "phishing_model.pkl"
    joblib.dump(model, out_path)
    print(f"      -> Tersimpan di {out_path}")


if __name__ == "__main__":
    main()
