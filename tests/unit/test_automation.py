import os
import json
import pytest
from scripts import (
    github_api,
    github_governance,
    azure_to_github_migration,
    productivity_metrics,
)


def test_github_api_request_mock(monkeypatch):
    class MockResponse:
        def __init__(self, data):
            self.data = data
            self.status = 200

        def read(self):
            return json.dumps(self.data).encode("utf-8")

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            pass

    def mock_urlopen(req):
        return MockResponse({"test_key": "test_value"})

    import urllib.request

    monkeypatch.setattr(urllib.request, "urlopen", mock_urlopen)

    status, data = github_api.make_github_request(
        "https://api.github.com/repos/mock-repo", "token"
    )
    assert status == 200
    assert data["test_key"] == "test_value"


def test_github_governance_local_checks():
    checks = github_governance.check_local_governance()
    assert isinstance(checks, dict)
    assert "codeowners_exists" in checks
    assert "pr_template_exists" in checks
    assert "readme_exists" in checks


def test_azure_migration_simulation():
    repos_file = "migration/sample-azure-repositories.yml"
    config_file = "migration/sample-migration-config.yml"

    # Run simulator function
    azure_to_github_migration.simulate_migration(repos_file, config_file)

    # Verify migration outputs
    report_path = "migration/reports/migration-report.json"
    assert os.path.exists(report_path)
    with open(report_path, "r") as f:
        report = json.load(f)
        assert report["migration_status"] == "COMPLETED"
        assert report["total_repositories"] == 2

    # Verify generated action workflows
    assert os.path.exists("migration/generated_workflows/payment-api/ci_build_gha.yml")
    assert os.path.exists(
        "migration/generated_workflows/customer-service/service_main_ci_gha.yml"
    )


def test_productivity_metrics_generation():
    sample = productivity_metrics.generate_sample_metrics()
    assert "key_performance_indicators" in sample
    assert sample["data_source"] == "sample_simulated_dataset"

    json_path = "metrics/productivity-report.json"
    csv_path = "metrics/productivity-report.csv"

    # Run output save
    productivity_metrics.save_report(sample, json_path, csv_path)

    assert os.path.exists(json_path)
    assert os.path.exists(csv_path)
