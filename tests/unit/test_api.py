from fastapi.testclient import TestClient
from devsecure_api.main import app
from devsecure_api.routes.metrics import APIMetrics

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "Welcome" in data["message"]
    assert data["docs"] == "/docs"
    assert data["health"] == "/health"
    assert data["version"] == "/version"


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "app" in data


def test_version():
    response = client.get("/version")
    assert response.status_code == 200
    data = response.json()
    assert "version" in data
    assert "app" in data


def test_status():
    response = client.get("/api/v1/status")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "operational"
    assert "system" in data
    assert "cpu_usage_percent" in data["system"]
    assert "memory_usage_percent" in data["system"]
    assert "uptime_seconds" in data["system"]


def test_echo_success():
    payload = {"hello": "world", "number": 123}
    response = client.post("/api/v1/echo", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "echo"
    assert data["payload"] == payload


def test_echo_invalid_json():
    # Sending invalid data (not JSON)
    response = client.post("/api/v1/echo", content="not-a-json")
    assert response.status_code == 422


def test_metrics():
    # Hit routes to generate metrics data
    client.get("/")
    client.get("/health")

    response = client.get("/api/v1/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "total_requests_count" in data
    assert "average_latency_seconds" in data
    assert "status_codes" in data
    assert "endpoint_hits" in data
    assert data["total_requests_count"] > 0


def test_invalid_route():
    response = client.get("/invalid-route-does-not-exist")
    assert response.status_code == 404


def test_global_exception_handler(monkeypatch):
    # Mock SystemService.get_system_stats to raise a ValueError
    from devsecure_api.services.system_service import SystemService

    def mock_raise():
        raise ValueError("Simulated error")

    monkeypatch.setattr(SystemService, "get_system_stats", mock_raise)

    response = client.get("/api/v1/status")
    assert response.status_code == 500
    data = response.json()
    assert "detail" in data
    assert "Simulated error" in data["error"]
