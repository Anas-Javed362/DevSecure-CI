from typing import Any

from fastapi import APIRouter


class APIMetrics:
    total_requests: int = 0
    total_processing_time: float = 0.0
    status_codes: dict[int, int] = {}
    endpoint_hits: dict[str, int] = {}

    @classmethod
    def record_request(cls, endpoint: str, status_code: int, duration: float):
        cls.total_requests += 1
        cls.total_processing_time += duration
        cls.status_codes[status_code] = cls.status_codes.get(status_code, 0) + 1
        cls.endpoint_hits[endpoint] = cls.endpoint_hits.get(endpoint, 0) + 1

    @classmethod
    def get_metrics(cls) -> dict[str, Any]:
        avg_latency = (
            cls.total_processing_time / cls.total_requests
            if cls.total_requests > 0
            else 0.0
        )
        return {
            "total_requests_count": cls.total_requests,
            "average_latency_seconds": round(avg_latency, 6),
            "status_codes": cls.status_codes,
            "endpoint_hits": cls.endpoint_hits,
        }


router = APIRouter(prefix="/api/v1")


@router.get("/metrics", tags=["API v1"])
async def get_metrics():
    """Expose API and system performance metrics."""
    return APIMetrics.get_metrics()
