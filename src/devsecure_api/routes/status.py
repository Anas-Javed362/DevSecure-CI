from typing import Any

from fastapi import APIRouter

from devsecure_api.config import settings
from devsecure_api.services.system_service import SystemService

router = APIRouter(prefix="/api/v1")


@router.get("/status", tags=["API v1"])
async def get_status():
    """Get system and application status information."""
    stats = SystemService.get_system_stats()
    return {
        "status": "operational",
        "environment": settings.ENV,
        "system": stats,
    }


@router.post("/echo", tags=["API v1"])
async def post_echo(payload: dict[str, Any]):
    """Echo back the posted JSON payload."""
    return {
        "message": "echo",
        "payload": payload,
    }
