# DevSecure-CI — Enterprise GitHub Actions & DevSecOps Platform

DevSecure-CI is an enterprise-style GitHub Actions and DevSecOps platform demonstrating reusable CI/CD pipelines, repository governance automation, security controls, Azure DevOps migration workflows, Docker delivery, and developer productivity analytics.

This repository was built as an enterprise-style portfolio project aligned with the requirements of MetLife Job ID 19669 (GitHub Enterprise / DevSecOps / CI/CD). It represents standard enterprise blueprints and simulations and does not belong to or represent MetLife's internal infrastructure.

---

## Problem

Large-scale engineering organizations often face major operational friction and security risks due to:
* Pipeline Fragmentation: Development teams author custom, inconsistent CI/CD pipelines, causing security gaps and configuration drift.
* Vulnerability Exposure: Critical vulnerabilities, outdated dependencies, and secrets are accidentally pushed to registries due to a lack of security gates.
* Legacy Platform Migration: Migrating legacy pipelines and configurations from platforms like Azure DevOps manually is slow and prone to errors.
* Lack of Visibility: Engineering leaders lack standardized metrics on deployment frequency, pipeline run times, and cycle times.

---

## Solution

DevSecure-CI addresses these challenges by implementing a standardized repository compliance and software delivery environment:
* Reusable Action Workflows: Decouples build execution logic from repository triggers to enforce uniform security checks.
* Repository Governance Automation: Implements custom Python CLI scripts to validate configurations, manage branch protections, and onboard repositories.
* Pipeline Migration Translator: Simulates Azure DevOps pipeline mapping, variable translation, and Actions workflow generation.
* Productivity Analytics: Aggregates DORA metrics from Actions runs and visualizes developer KPIs on a web dashboard.

---

## Architecture

### Main Release & Deployment Pipeline
```mermaid
graph TD
    Developer -->|Push / PR| GH_Repo["GitHub Repository"]
    GH_Repo -->|Triggers| PR_Checks["Pull Request Checks"]
    
    subgraph PR_Checks ["Pull Request Governance & Checks"]
        Gov_Gate["Governance Guardrail (github_governance.py)"]
        CI_Workflow["CI Pipeline (reusable-python-ci.yml)"]
        Sec_Workflow["Security Scan (reusable-security-scan.yml)"]
        Dkr_Workflow["Docker Build (reusable-docker-build.yml)"]
    end
    
    CI_Workflow -->|Runs| Tests["Pytest (94.74% Cov)"]
    CI_Workflow -->|Checks| Lint["Ruff & Black"]
    
    Sec_Workflow -->|SAST| Bandit["Bandit Scan"]
    Sec_Workflow -->|SCA / FS| Trivy["Trivy File Scan"]
    
    Dkr_Workflow -->|Container scan| Trivy_Img["Trivy Image Scan"]
    Dkr_Workflow -->|Metadata| Syft["SBOM (Syft)"]
    
    Trivy_Img -->|Push| GHCR["GitHub Container Registry (GHCR.io)"]
    
    GHCR -->|Promote| Staging["Staging Env"]
    Staging -->|Verify| Smoke["Smoke Check"]
    Smoke -->|Manual approval| Production["Production Env"]
    Production -->|Failed check| Rollback["Container Rollback (docs/rollback.md)"]
```

### Parallel Management & Metrics Layer
```mermaid
graph LR
    API_Trigger["GitHub API Trigger"] --> Gov_Script["scripts/github_governance.py"]
    Gov_Script -->|1. Inspect| Inspections["Repository Compliance Audit"]
    Gov_Script -->|2. Validate| Policies["Policies Check (branch-protection.yml)"]
    Gov_Script -->|3. Onboard| Onboarding["New Repo Creation (repository-template.yml)"]

    API_Pull["GitHub REST API"] --> Prod_Script["scripts/productivity_metrics.py"]
    Prod_Script -->|Dumps| Data_Out["metrics/productivity-report.json"]
    Data_Out -->|Visualizes| Dashboard["dashboard/productivity_dashboard.py (Streamlit)"]
```

### Azure DevOps to GitHub Migration Simulator
```mermaid
graph TD
    Azure_DevOps["Azure DevOps Organization"] -->|1. Discovery| Migrator["scripts/azure_to_github_migration.py"]
    Migrator -->|2. Maps| Metadata["sample-azure-repositories.yml"]
    Migrator -->|3. Converts| Pipelines["GHA Workflows (generated_workflows/)"]
    Migrator -->|4. Translates| Secrets["Variables & Secrets Mapping"]
    Migrator -->|5. Validates| Report["migration/reports/migration-report.json"]
```

---

## Technology Stack

| Category | Technologies |
|---|---|
| Web Framework | FastAPI, Uvicorn, Pydantic, Pydantic Settings |
| Testing & Quality | Pytest, Pytest-Cov, HTTPX, Ruff, Black |
| Analytics | Streamlit, Pandas |
| Containerization | Docker, Docker Compose |
| CI/CD Platform | GitHub Actions (reusable workflows), GitHub Container Registry (GHCR) |
| Security Controls | CodeQL, Bandit, Trivy, Syft, Dependabot |

---

## Key Capabilities

* Reusable Workflows: Centrally managed CI, security, and container build pipelines.
* Governance CLI: Evaluates local workspaces against policy files, ensuring required branch protection elements and file structures exist.
* Self-Service Onboarding: Creates compliant repository setups from onboarding configuration templates.
* Migration Simulator: Discovers source repositories and automatically translates variables, policies, and pipelines to GitHub equivalents.
* Metrics Engine: Extracts PR lead times, review speeds, and workflow completion rates.
* Visual Dashboard: Streamlit-based web interface to monitor monthly developer productivity trends.

---

## Repository Structure

```
DevSecure-CI/
├── .github/
│   ├── workflows/                  # Reusable and trigger-level workflows
│   ├── workflow-templates/         # Center of Excellence (COE) templates
│   ├── ISSUE_TEMPLATE/             # Standard bug and feature issue templates
│   ├── PULL_REQUEST_TEMPLATE.md    # PR checklists and gating rules
│   └── CODEOWNERS                  # Directory review assignments
├── src/
│   └── devsecure_api/              # FastAPI application source code
├── tests/
│   ├── unit/                       # Unit tests for the API and scripts
│   └── integration/                # API endpoint and settings integration tests
├── scripts/                        # REST API governance and migration python scripts
├── governance/                     # Local compliance configurations and templates
├── migration/                      # Source mappings and generated workflows
├── dashboard/                      # Streamlit productivity dashboard UI
├── docs/                           # Strategic architecture and manuals
├── Dockerfile                      # Multi-stage non-root container configuration
├── docker-compose.yml              # Local container orchestrations
├── Makefile                        # Unix task runner configuration
├── make.bat                        # Windows task runner wrapper script
├── pyproject.toml                  # Lint and coverage configurations
└── requirements.txt                # Dependency packages manifest
```

---

## Local Setup

### 1. Installation
To configure the Python virtual environment and install packages:

Windows:
```batch
make.bat setup
```

Linux/macOS:
```bash
make setup
```

### 2. Run Quality Checks
To format, lint, and run the test suite with security SAST checks:

Windows:
```batch
make.bat all
```

Linux/macOS:
```bash
make all
```

---

## Running the API

Start the FastAPI application locally:

Windows:
```batch
make.bat run
```

Linux/macOS:
```bash
make run
```

Access the service local URLs:
* Swagger Documentation: http://localhost:8000/docs
* Health Check Endpoint: GET http://localhost:8000/health
* System Status Endpoint: GET http://localhost:8000/api/v1/status

---

## Testing

Run unit and integration tests with coverage tracking:
```bash
.venv/bin/pytest --cov=src/devsecure_api --cov-report=term-missing
```
The test suite validates:
* API router response payloads and HTTP status codes
* Logging and latency middleware functions
* Automation script mock responses
* Environment variables and settings loading

---

## Docker

The application container uses a multi-stage Docker build config:
* Separation of Concerns: Resolves compilation dependencies in the build stage, keeping the runtime footprint minimal.
* Non-Root Security: Runs under a non-root system user (appuser with UID 10001) with restricted filesystem parameters.
* Health Check: Configures a native Python check to monitor container responsiveness.

To run the container locally via Docker Compose:
```bash
docker-compose up --build
```

---

## CI/CD

Pipeline triggers are managed through decoupled, reusable workflows in the `.github/` folder:
* reusable-python-ci.yml: Runs linter checks, formats checks, runs pytests, and verifies coverage.
* reusable-security-scan.yml: Executes local Bandit SAST and Trivy filesystem scans.
* reusable-docker-build.yml: Compiles the container, runs Trivy image audits, generates Syft SBOMs, and publishes to GHCR.
* ci.yml / security.yml / docker.yml: Main trigger pipelines invoking the reusable templates.
* cd.yml: conceptualizes deployment promotion with staging and production protection gates.

---

## DevSecOps

The platform enforces a multi-layer DevSecOps audit pipeline:
1. SAST (Static Application Security Testing): Bandit checks Python source code for security anti-patterns.
2. SCA (Software Composition Analysis): Trivy filesystem checks discover package vulnerabilities in requirements.txt.
3. CodeQL Analysis: Semantic analysis engine scanning for data flow issues (runs inside GHA).
4. Container Security: Trivy scans Docker image layers for vulnerabilities.
5. Supply Chain SBOM: Syft generates SPDX-compliant SBOM files to track third-party dependencies.
6. Environment Secrets Protection: Enforces .env exclusions and GitHub secrets mapping to prevent credential exposure.

---

## Repository Governance

Repository compliance is managed using policy-as-code files:
* Validate Policies: Audits local configuration states against compliance policies:
  ```bash
  python scripts/github_governance.py validate
  ```
  Generates reports in `governance/reports/governance-report.json`.
* Repository Onboarding: Provisions standardized repositories using schemas:
  ```bash
  python scripts/github_governance.py onboard --config governance/repository-template.yml
  ```
  Validates parameters and applies visibility, settings, and protection rules.

---

## Azure DevOps Migration Simulator

The tool `scripts/azure_to_github_migration.py` translates legacy configurations:
1. Parsing: Discovers source metadata from `migration/sample-azure-repositories.yml`.
2. Variable Translation: Mapped plain variables are prepared, and secrets are flagged as MANUAL_ACTION_REQUIRED to ensure secure re-entry.
3. Pipeline Conversion: Translates Azure Pipelines YAML configurations to GitHub Actions workflows in `migration/generated_workflows/`.
4. Outputs the migration results report to `migration/reports/migration-report.json`.

---

## Developer Productivity

Track developer velocity and DORA engineering metrics:
1. Run the productivity collector:
   ```bash
   python scripts/productivity_metrics.py
   ```
   Generates reports in CSV and JSON formats.
2. Run the Streamlit web dashboard:
   ```bash
   streamlit run dashboard/productivity_dashboard.py
   ```
   Visualizes PR cycle times, review times, and build success rates in your browser at http://localhost:8501.

---

## GitHub Copilot Adoption

The corporate integration strategy is documented in `docs/copilot-adoption.md`:
* Policy Enforcement: Details blocking suggestions matching public code to avoid IP licensing risks.
* Data Protection: Restricts IDE suggestions on sensitive directories using `.copilotignore` rules.
* Developer Onboarding: Guidance on prompting strategies, automated test generation, and review validation requirements.

---

## Implementation Status

### Fully Implemented and Locally Verified
* FastAPI Application: Operational endpoints verified using tests.
* 94.74% Code Coverage: Verified locally via pytest-cov.
* Ruff & Black Formatting: Lint compliance verified locally.
* Bandit Security SAST: Validated locally with zero warnings.
* Governance Validation: Local checks validate files and output JSON compliance audits.
* Migration Simulator: Mapped repositories and generated converted Actions workflows.
* Productivity Engine: Generates DORA metrics logs in CSV and JSON formats.
* Streamlit Dashboard: Reads metrics and renders line/bar charts.
* Windows make.bat Wrapper: Replicates Makefile targets.

### Implemented and Requires GitHub
* GitHub Actions Executions: Trigger logic runs on GHA runner agents.
* GHCR Container Push: Publishing images to ghcr.io requires runner token credentials.
* CodeQL SAST Scan: Database compilation and analysis runs in GitHub-hosted actions.
* Dependabot updates: Automated PR generations are initiated by Dependabot.
* Environment Protection Gates: Approval workflows require GitHub environment setups.
* Live GitHub REST API updates: Script writes require an active admin-scoped GITHUB_TOKEN.

### Enterprise Concepts / Documentation
* Enterprise Access Governance: SAML sync, IdP mappings, and RBAC detailed in docs/github-enterprise.md.
* Self-Hosted Runner Scaling: ARC auto-scaling policies detailed in docs/self-hosted-runners.md.
* Copilot Corporate Policies: Vetting suggestions detailed in docs/copilot-adoption.md.
* Deployment & Rollback: Recovery procedures detailed in docs/rollback.md.

---

## Verification Results

* Pytest Suite: PASSED (15 test cases)
* Code Coverage: 94.74% (Application)
* Ruff Linter: PASS (All files compliant)
* Black Formatter: PASS (100% formatted)
* Bandit SAST: PASS (Zero issues identified)
* Governance Validator: PASS (All required assets present)
* Migration Translator: PASS (Successfully generated GHA workflows)
* Productivity metrics: PASS (Metrics log generated)

---

## Enterprise Relevance

This project demonstrates the core patterns required to administer enterprise GitHub organizations:
* Center of Excellence Standardisation: Restricts pipeline divergence using reusable templates.
* Infrastructure Security: Secures applications by isolating code, container, and supply chain layers.
* Process Automation: Cuts developer onboarding and migration overhead from days to minutes.
* Velocity Analytics: Translates runner logs into actionable engineering metrics.

---

## Limitations

* Local Docker Execution: Standalone image builds and scans require a running local Docker daemon.
* Live REST API operations: Writing branch protection rules or provisioning teams via python scripts requires a high-privilege GITHUB_TOKEN.
* Secrets Migration: Secrets are marked as MANUAL_ACTION_REQUIRED and replaced with placeholders to prevent secure extraction.

---

## Future Improvements

* Live Azure DevOps API Integrations: Dynamically fetch active pipeline configurations during migration dry-runs.
* Interactive Onboarding Web UI: Allow team leads to provision repositories via a browser form instead of YAML templates.
* Automated Cluster Rollbacks: Trigger automatic GHA deployment rollbacks using live Prometheus alerts.

---

## Alignment with GitHub Enterprise / DevSecOps Roles

* Requirement: Modernize CI/CD
  * Project: Reusable GitHub Actions workflows (`workflow_call`)

* Requirement: GitHub Enterprise governance
  * Project: Repository governance automation + policy validation CLI

* Requirement: DevSecOps
  * Project: CodeQL + Trivy + Bandit + SBOM + dependency controls

* Requirement: Automation
  * Project: GitHub REST API + Python automation scripts

* Requirement: Azure DevOps migration
  * Project: Migration simulator + workflow converter

* Requirement: Developer productivity
  * Project: GitHub metrics aggregation + Streamlit dashboard

* Requirement: Collaboration
  * Project: CODEOWNERS + PR templates + issue templates

* Requirement: GitHub Copilot adoption
  * Project: Copilot adoption strategy and developer workflow documentation
#   D e v S e c u r e - C I  
 