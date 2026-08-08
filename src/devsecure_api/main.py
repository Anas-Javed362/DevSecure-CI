import logging
import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from devsecure_api.config import settings
from devsecure_api.routes import health, metrics, status
from devsecure_api.routes.metrics import APIMetrics

# Setup structured logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger("devsecure_api")

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Enterprise GitHub Actions + DevSecOps Showcase API",
    debug=settings.DEBUG,
)

# CORS middleware for testing connectivity
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request logging & metrics collection middleware
@app.middleware("http")
async def log_and_metrics_middleware(request: Request, call_next):
    start_time = time.time()
    endpoint = request.url.path
    method = request.method

    try:
        response = await call_next(request)
        status_code = response.status_code
    except Exception as e:
        status_code = 500
        logger.error(f"Unhandled request error: {method} {endpoint} - {str(e)}")
        response = JSONResponse(
            status_code=500,
            content={"detail": "An internal server error occurred.", "error": str(e)},
        )
    finally:
        duration = time.time() - start_time
        # Record metrics excluding swagger/openapi schemas
        if not (endpoint.startswith("/docs") or endpoint.startswith("/openapi.json")):
            APIMetrics.record_request(f"{method} {endpoint}", status_code, duration)

        logger.info(
            f"{method} {endpoint} - Status: {status_code} - Duration: {duration:.4f}s"
        )

    return response


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Exception encountered for {request.method} {request.url.path}")
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred.", "error": str(exc)},
    )


# Include routers
app.include_router(health.router)
app.include_router(status.router)
app.include_router(metrics.router)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint of the DevSecure API."""
    return {
        "message": "Welcome to the DevSecure API!",
        "docs": "/docs",
        "health": "/health",
        "version": "/version",
    }
