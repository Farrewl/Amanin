from fastapi import APIRouter

from app.api.v1.endpoints import health, url_scanner

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(url_scanner.router, prefix="/detect", tags=["detection"])
