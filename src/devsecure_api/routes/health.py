from fastapi import APIRouter

from devsecure_api.config import settings

router = APIRouter()


@router.get("/health", tags=["System"])
async def get_health():
    """Health check endpoint to verify service availability."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENV,
    }


@router.get("/version", tags=["System"])
async def get_version():
    """Version check endpoint."""
    return {
        "version": settings.APP_VERSION,
        "app": settings.APP_NAME,
    }
