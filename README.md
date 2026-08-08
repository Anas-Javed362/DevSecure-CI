

# DevSecure-CI

## Enterprise GitHub Actions & DevSecOps Platform

DevSecure-CI is an enterprise-style GitHub Actions and DevSecOps platform demonstrating reusable CI/CD pipelines, repository governance automation, security controls, Azure DevOps migration workflows, Docker delivery, and developer productivity analytics.

This is an independent portfolio project based on enterprise DevSecOps patterns and simulations. It does not represent any internal infrastructure or proprietary systems.

---

## Problem

Large engineering organizations commonly face:

- Fragmented and inconsistent CI/CD pipelines
- Vulnerability and dependency exposure
- Manual migration from legacy CI/CD platforms
- Limited visibility into engineering productivity
- Inconsistent repository governance

---

## Solution

DevSecure-CI provides a standardized software delivery platform with:

- Reusable GitHub Actions workflows
- Repository governance automation
- Security and compliance checks
- Azure DevOps migration simulation
- Docker build and security scanning
- SBOM generation
- Developer productivity analytics

---

## Architecture

### CI/CD and DevSecOps Pipeline

```mermaid
flowchart TD
    Developer -->|Push / Pull Request| GitHub["GitHub Repository"]

    GitHub --> Governance["Governance Checks"]
    GitHub --> CI["Reusable CI Pipeline"]
    GitHub --> Security["Security Pipeline"]
    GitHub --> Docker["Docker Pipeline"]

    Governance --> Policies["Policy Validation"]

    CI --> Tests["Pytest"]
    CI --> Quality["Ruff + Black"]

    Security --> Bandit["Bandit"]
    Security --> TrivyFS["Trivy Filesystem Scan"]
    Security --> CodeQL["CodeQL"]

    Docker --> Image["Docker Image"]
    Image --> TrivyImage["Trivy Image Scan"]
    Image --> SBOM["Syft SBOM"]
    Image --> GHCR["GitHub Container Registry"]

    GHCR --> Staging["Staging"]
    Staging --> Smoke["Smoke Check"]
    Smoke --> Production["Production"]
````

### Governance and Productivity Layer

```mermaid
flowchart LR
    GitHubAPI["GitHub REST API"] --> Governance["Governance Automation"]
    Governance --> Audit["Compliance Audit"]
    Governance --> Onboarding["Repository Onboarding"]

    GitHubAPI --> Metrics["Productivity Metrics"]
    Metrics --> Reports["JSON / CSV Reports"]
    Reports --> Dashboard["Streamlit Dashboard"]
```

### Azure DevOps Migration

```mermaid
flowchart LR
    Azure["Azure DevOps"] --> Migrator["Migration Simulator"]
    Migrator --> Mapping["Repository & Pipeline Mapping"]
    Mapping --> Workflows["GitHub Actions Workflows"]
    Mapping --> Secrets["Variables & Secrets Mapping"]
    Workflows --> Report["Migration Report"]
```

---

## Key Capabilities

| Capability         | Description                                        |
| ------------------ | -------------------------------------------------- |
| Reusable CI/CD     | Centralized reusable GitHub Actions workflows      |
| Governance         | Repository compliance and policy validation        |
| Security           | CodeQL, Bandit, Trivy and dependency controls      |
| Container Security | Docker scanning and SBOM generation                |
| Migration          | Azure DevOps to GitHub Actions workflow conversion |
| Automation         | GitHub REST API-based repository automation        |
| Analytics          | DORA-style developer productivity metrics          |
| Dashboard          | Streamlit-based productivity visualization         |

---

## Technology Stack

| Category         | Technologies               |
| ---------------- | -------------------------- |
| Backend          | FastAPI, Uvicorn, Pydantic |
| CI/CD            | GitHub Actions             |
| Security         | CodeQL, Bandit, Trivy      |
| Containerization | Docker, Docker Compose     |
| Registry         | GitHub Container Registry  |
| SBOM             | Syft                       |
| Testing          | Pytest, Pytest-Cov, HTTPX  |
| Code Quality     | Ruff, Black                |
| Analytics        | Streamlit, Pandas          |
| Automation       | Python, GitHub REST API    |

---

## Repository Structure

```text
DevSecure-CI/
│
├── .github/
│   ├── workflows/
│   ├── workflow-templates/
│   ├── ISSUE_TEMPLATE/
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── CODEOWNERS
│
├── src/
│   └── devsecure_api/
│
├── tests/
│   ├── unit/
│   └── integration/
│
├── scripts/
│
├── governance/
├── migration/
├── dashboard/
├── docs/
│
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── make.bat
├── pyproject.toml
├── requirements.txt
└── README.md
```

---

## Local Setup

### Windows

```bash
make.bat setup
```

### Linux / macOS

```bash
make setup
```

---

## Run Quality Checks

### Windows

```bash
make.bat all
```

### Linux / macOS

```bash
make all
```

This runs formatting, linting, tests, coverage, and security checks.

---

## Run FastAPI

```bash
make run
```

Or:

```bash
uvicorn devsecure_api.main:app --host 0.0.0.0 --port 8000
```

API documentation:

```text
http://localhost:8000/docs
```

Health check:

```text
http://localhost:8000/health
```

System status:

```text
http://localhost:8000/api/v1/status
```

---

## Testing

Run the test suite:

```bash
pytest --cov=src/devsecure_api --cov-report=term-missing
```

The tests cover:

* API responses and status codes
* Middleware and logging
* Automation scripts
* Configuration and environment settings

---

## Docker

The application uses a multi-stage Docker build with:

* Separate build and runtime stages
* Non-root container execution
* Restricted runtime configuration
* Container health checks

Run locally:

```bash
docker-compose up --build
```

---

## CI/CD Pipeline

The `.github/` directory contains reusable workflows for:

* Python CI
* Security scanning
* Docker builds
* Container vulnerability scanning
* SBOM generation
* GHCR publishing
* Deployment promotion

Pipeline flow:

```text
Pull Request
     |
     v
Governance
     |
     v
CI Checks
     |
     +-- Tests
     +-- Ruff
     +-- Black
     |
     v
Security
     |
     +-- Bandit
     +-- CodeQL
     +-- Trivy
     |
     v
Docker Build
     |
     +-- Image Scan
     +-- SBOM
     |
     v
GHCR
     |
     v
Deployment
```

The reusable workflow and security components are part of the project's core implementation. 

---

## DevSecOps Controls

The platform implements multiple security layers:

1. **SAST** — Bandit
2. **Code Analysis** — CodeQL
3. **Dependency Scanning** — Trivy
4. **Container Scanning** — Trivy
5. **SBOM Generation** — Syft
6. **Secret Protection** — `.env` exclusions and GitHub secrets

These controls are described in the project's DevSecOps implementation. 

---

## Repository Governance

Validate repository compliance:

```bash
python scripts/github_governance.py validate
```

Repository onboarding:

```bash
python scripts/github_governance.py onboard \
  --config governance/repository-template.yml
```

Governance automation validates repository structures, policies, and required configuration assets. 

---

## Azure DevOps Migration

The migration simulator converts legacy Azure DevOps configurations into GitHub Actions workflows.

```bash
python scripts/azure_to_github_migration.py
```

The process includes:

1. Source repository discovery
2. Pipeline mapping
3. Variable translation
4. GitHub Actions workflow generation
5. Migration report generation

Secrets are intentionally flagged for manual re-entry rather than automatically extracted. 

---

## Developer Productivity

Generate productivity metrics:

```bash
python scripts/productivity_metrics.py
```

Run the dashboard:

```bash
streamlit run dashboard/productivity_dashboard.py
```

The dashboard visualizes metrics such as PR cycle time, review time, and workflow success rates. 

---

## Verification

| Component            | Status |
| -------------------- | ------ |
| Pytest               | PASS   |
| Code Coverage        | 94.74% |
| Ruff                 | PASS   |
| Black                | PASS   |
| Bandit               | PASS   |
| Governance Validator | PASS   |
| Migration Simulator  | PASS   |
| Productivity Metrics | PASS   |

The uploaded project documentation records 15 passing tests, 94.74% application coverage, and successful local validation of the governance, migration, and productivity components. 

---

## Implementation Status

### Locally Verified

* FastAPI application
* Automated tests
* Code coverage
* Ruff and Black
* Bandit security scanning
* Governance validation
* Migration simulator
* Productivity metrics
* Streamlit dashboard
* Windows Make wrapper

### Requires GitHub Environment

* GitHub Actions execution
* GHCR publishing
* CodeQL execution
* Dependabot updates
* Environment protection gates
* Live GitHub REST API operations

These distinctions are important because the repository contains both locally executable functionality and GitHub-hosted enterprise workflows. 

---

## Enterprise DevSecOps Concepts Demonstrated

* GitHub Actions standardization
* Reusable CI/CD workflows
* Repository governance
* DevSecOps automation
* Security-as-code
* Container security
* SBOM generation
* Azure DevOps migration
* GitHub REST API automation
* Developer productivity analytics
* CODEOWNERS and PR governance
* GitHub Copilot adoption strategy

---

## Limitations

* Local Docker execution requires a running Docker daemon.
* Live GitHub administration requires an appropriately scoped `GITHUB_TOKEN`.
* Secrets migration requires manual configuration.
* Some enterprise capabilities are documented simulations rather than live enterprise infrastructure.

These limitations are explicitly documented in the project. 

---

## Future Improvements

* Live Azure DevOps API integration
* Interactive repository onboarding UI
* Automated deployment rollback using monitoring alerts

---

## License

MIT License

```

This version is **structured enough for a serious GitHub portfolio repository without becoming unnecessarily large**. It keeps your actual architecture, implementation status, verification results, and enterprise/DevSecOps positioning instead of turning the README into a resume.
```
