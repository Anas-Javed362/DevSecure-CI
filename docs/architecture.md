# DevSecure-CI Platform Architecture

This document describes the design principles, structural layers, and interaction workflows of the **DevSecure-CI** enterprise platform showcase.

## System Components

The platform consists of three core layers that work in parallel:

```mermaid
graph TD
    subgraph "Application Workload Layer"
        API[FastAPI Web Server]
        SVC[SystemService]
        MET[APIMetrics Middleware]
    end

    subgraph "CI/CD & DevSecOps Layer"
        CI[ci.yml Pipeline]
        SEC[security.yml Scanner]
        DKR[docker.yml Builder]
        RE_CI[reusable-python-ci.yml]
        RE_SEC[reusable-security-scan.yml]
        RE_DKR[reusable-docker-build.yml]
    end

    subgraph "Platform Automation & Governance"
        GOV[github_governance.py]
        MIG[azure_to_github_migration.py]
        PRD[productivity_metrics.py]
        DSH[Streamlit Dashboard]
    end

    API --> SVC
    API --> MET
    
    CI --> RE_CI
    SEC --> RE_SEC
    DKR --> RE_DKR
    
    GOV -->|Configures Policies| CI
    PRD -->|Loads API Data| DSH
    MIG -->|Converts Pipelines| CI
```

### 1. Application Workload Layer
* **FastAPI Application (`src/devsecure_api`)**: Serving core metrics, system status, version, and health endpoints.
* **Metrics Middleware (`APIMetrics`)**: A custom middleware intercepting incoming requests to calculate processing latency, methods, and status codes.
* **System Service (`SystemService`)**: Interfaces with the OS via `psutil` to retrieve CPU/Memory load and uptime statistics.

### 2. CI/CD & DevSecOps Platform Layer
* **Reusable Workflows**: Standardised templates for CI, security compliance, and container builds located under `.github/workflows/`. They decouple implementation details from consumer repository triggers.
* **Workflow Templates**: Configuration presets located in `.github/workflow-templates/` to enable rapid repository onboarding in line with enterprise Center of Excellence (COE) specifications.

### 3. Platform Automation & Governance
* **Governance Tool (`github_governance.py`)**: A command-line script utilizing the GitHub REST API to validate repository permissions, enforce default branch rules, verify CODEOWNERS files, and onboarding configurations.
* **Migration Engine (`azure_to_github_migration.py`)**: An automation simulator translating Azure DevOps variables, branches, policies, and pipelines into GitHub Actions YAML configurations.
* **Productivity Tracker (`productivity_metrics.py` & `productivity_dashboard.py`)**: Collects workflow performance and velocity indicators, visualising them on a Streamlit dashboard.
