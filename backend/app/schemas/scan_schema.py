"""
scan_schema.py
--------------
Pydantic request/response models untuk endpoint deteksi URL, mengikuti
format JSON persis seperti pada spesifikasi (Prompt 1).
"""

from typing import List, Literal

from pydantic import BaseModel, Field


class ScanRequest(BaseModel):
    url: str = Field(
        ...,
        min_length=3,
        description="URL yang akan dianalisis",
        examples=["https://example.com"],
    )


class ScanResponse(BaseModel):
    url: str
    status: Literal["success", "error"]
    threat_score: int = Field(..., ge=0, le=100, description="Skor risiko 0-100")
    risk_level: Literal["SAFE", "SUSPICIOUS", "HIGH"]
    detected_features: List[str]
    scan_timestamp: str

    model_config = {
        "json_schema_extra": {
            "example": {
                "url": "https://example.com",
                "status": "success",
                "threat_score": 85,
                "risk_level": "HIGH",
                "detected_features": [
                    "IP address used instead of domain",
                    "Excessive subdomains",
                    "High character entropy",
                ],
                "scan_timestamp": "2026-08-12T20:00:00Z",
            }
        }
    }
