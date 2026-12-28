"""
ml_classifier.py
-----------------
Wrapper inference di atas model klasifikasi phishing yang sudah dilatih
(lihat `train_model.py` di root backend/). Mengubah probabilitas model
menjadi threat_score (0-100), risk_level, dan daftar detected_features
yang bisa dibaca manusia untuk ditampilkan di frontend.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import List, Tuple

import joblib
import numpy as np

from app.config import settings
from app.core.feature_extractor import URLFeatures, extract_features

MODEL_PATH = Path(
    os.getenv("PHISHING_MODEL_PATH", Path(__file__).parent / "phishing_model.pkl")
)

_model = None


def _load_model():
    global _model
    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Model tidak ditemukan di {MODEL_PATH}. "
                "Jalankan `python train_model.py` di folder backend/ terlebih dahulu."
            )
        _model = joblib.load(MODEL_PATH)
    return _model


def _risk_level(threat_score: int) -> str:
    # Ambang batas ini mengikuti spesifikasi roadmap:
    # SAFE 0-30, SUSPICIOUS 31-70, HIGH 71-100.
    if threat_score <= 30:
        return "SAFE"
    if threat_score <= 70:
        return "SUSPICIOUS"
    return "HIGH"


def _detected_features(features: URLFeatures) -> List[str]:
    reasons: List[str] = []
    if features.has_ip:
        reasons.append("IP address used instead of domain name")
    if features.has_shortener:
        reasons.append("Uses a known URL shortening service")
    if not features.has_https:
        reasons.append("No HTTPS encryption detected")
    if features.count_at > 0:
        reasons.append("Contains '@' symbol (redirect trick)")
    if features.subdomain_count >= 3:
        reasons.append(f"Excessive subdomains ({features.subdomain_count})")
    if features.shannon_entropy >= 4.3:
        reasons.append("High character entropy (randomised-looking URL)")
    if features.suspicious_word_count > 0:
        reasons.append(f"Suspicious keywords detected ({features.suspicious_word_count})")
    if features.suspicious_tld:
        reasons.append("Uses a top-level domain frequently abused for phishing")
    if features.has_port:
        reasons.append("Non-standard port specified in URL")
    if features.domain_age_days != -1 and features.domain_age_days < 90:
        reasons.append("Domain was registered very recently")
    if features.domain_age_days == -1:
        reasons.append("Domain age could not be verified (WHOIS unavailable)")
    if not reasons:
        reasons.append("No major red flags detected in URL structure")
    return reasons


def predict(url: str) -> Tuple[int, str, List[str], URLFeatures]:
    """Jalankan pipeline lengkap: ekstraksi fitur -> model -> hasil terstruktur."""
    model = _load_model()
    features = extract_features(url, lookup_whois=settings.ENABLE_WHOIS_LOOKUP)
    vector = np.array(features.to_vector()).reshape(1, -1)

    proba = model.predict_proba(vector)[0]
    phishing_index = list(model.classes_).index(1)
    threat_score = int(round(float(proba[phishing_index]) * 100))
    threat_score = max(0, min(100, threat_score))

    risk_level = _risk_level(threat_score)
    reasons = _detected_features(features)
    return threat_score, risk_level, reasons, features
