"""
main.py
-------
FastAPI entry point. Jalankan dengan:

    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

(dieksekusi dari dalam folder backend/)
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Cyber Detective Hub — API deteksi URL phishing berbasis Machine Learning.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/")
def root() -> dict:
    return {
        "service": settings.APP_NAME,
        "status": "running",
        "docs": "/docs",
        "detect_endpoint": f"{settings.API_V1_PREFIX}/detect/url",
    }
