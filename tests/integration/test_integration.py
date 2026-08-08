import os
import pytest
from fastapi.testclient import TestClient
from devsecure_api.main import app
from devsecure_api.config import Settings
from devsecure_api.routes.metrics import APIMetrics


def test_sequential_requests_and_metrics():
    client = TestClient(app)
    # Reset metrics state
    APIMetrics.total_requests = 0
    APIMetrics.total_processing_time = 0.0
    APIMetrics.status_codes = {}
    APIMetrics.endpoint_hits = {}

    # Make sequential API calls
    client.get("/")
    client.get("/health")
    client.get("/version")
    client.post("/api/v1/echo", json={"test": "integration"})

    # Check metrics accumulator
    response = client.get("/api/v1/metrics")
    assert response.status_code == 200
    metrics = response.json()

    assert metrics["total_requests_count"] == 4
    assert metrics["status_codes"].get("200") == 4
    assert metrics["endpoint_hits"].get("GET /") == 1
    assert metrics["endpoint_hits"].get("GET /health") == 1
    assert metrics["endpoint_hits"].get("GET /version") == 1
    assert metrics["endpoint_hits"].get("POST /api/v1/echo") == 1


def test_configuration_loading(monkeypatch):
    monkeypatch.setenv("APP_NAME", "Integration-Test-API")
    monkeypatch.setenv("ENV", "staging")
    monkeypatch.setenv("PORT", "9000")

    # Instantiate Settings to check loading from env
    new_settings = Settings()
    assert new_settings.APP_NAME == "Integration-Test-API"
    assert new_settings.ENV == "staging"
    assert new_settings.PORT == 9000
