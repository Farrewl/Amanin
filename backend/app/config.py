"""
config.py
---------
Konfigurasi aplikasi. Nilai bisa dioverride lewat environment variable
tanpa mengubah kode (lihat .env.example).
"""

import os


class Settings:
    APP_NAME: str = "Cyber Detective Hub API"
    APP_VERSION: str = "0.1.0"
    API_V1_PREFIX: str = "/api/v1"

    # Comma-separated di env, mis: CORS_ORIGINS=https://app.example.com,https://staging.example.com
    CORS_ORIGINS: list = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "*").split(",")
        if origin.strip()
    ]

    # WHOIS menambah ~1.5-2.5 detik latency per request (dibatasi hard
    # timeout di feature_extractor.py) dan di banyak lingkungan deploy
    # (serverless, container dengan egress terbatas, dst.) akan selalu
    # gagal/timeout. Default OFF supaya API tetap terasa instan; nyalakan
    # di server dengan akses outbound penuh lewat env var:
    #   ENABLE_WHOIS_LOOKUP=true
    ENABLE_WHOIS_LOOKUP: bool = os.getenv("ENABLE_WHOIS_LOOKUP", "false").lower() == "true"


settings = Settings()
