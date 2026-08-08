# Recruiter Guide: DevSecure-CI Platform

This guide provides a technical overview of the **DevSecure-CI** project, detailing the enterprise problems it solves, key architectural decisions, and how it aligns with the requirements of MetLife Job ID 19669.

---

## 📋 1. Project Overview & Business Problem

When large enterprises (like MetLife) scale their operations on GitHub:
* **Pipeline Fragmentation**: Different engineering teams write custom, inconsistent CI/CD pipelines, creating security gaps and making audits difficult.
* **Security & Vulnerability Exposure**: Without standardized scanning gates, insecure code, vulnerable packages, and secrets are accidentally pushed to registries.
* **Migration Overhead**: Migrating legacy pipelines and configurations from platforms like Azure DevOps manually is slow, error-prone, and causes configuration drift.
* **Lack of Visibility**: Platform teams lack consolidated data on DORA metrics (e.g. cycle times, build success rates).

**DevSecure-CI** is an enterprise-style showcase platform designed to solve these issues using standardized GitHub Actions reusable pipelines, repository governance automation, security scans, and migration utilities.

---

## 🏗️ 2. Platform Architecture & Engineering Decisions

* **FastAPI Microservice (`src/devsecure_api/`)**: Built a modular, high-performance web API. To minimize footprint, the project uses native Python libraries and `psutil` to retrieve system status metrics, avoiding heavy external frameworks.
* **Low-Dependency Scripting**: The automation scripts (`github_governance.py`, `azure_to_github_migration.py`) communicate with the GitHub REST API using Python's standard `urllib` module. This ensures scripts execute inside container environments without downloading untrusted packages.
* **Multi-Stage Containerization (`Dockerfile`)**: Implemented a multi-stage Docker build that isolates dependencies during build time. The final run image runs under a non-root user (`appuser` UID `10001`) with read-only filesystem parameters, reducing container attack surfaces.

---

## 🔧 3. Key Capability Domains

### A. CI/CD & Pipeline Standardization
* Centralized build steps using GitHub Actions **reusable workflows** (`workflow_call`).
* Decouples build logic from repository triggers, allowing developers to consume vetted pipeline templates.

### B. DevSecOps & Security Controls
* **SAST (Static Application Security Testing)**: Bandit scans Python source files for common security anti-patterns.
* **SCA & Container Scan**: Trivy checks filesystems and Docker layers for package vulnerabilities.
* **SBOM (Software Bill of Materials)**: Syft generates SPDX-compliant dependency reports to secure the supply chain.
* **Least-Privilege Permissions**: Workflows default to read-only (`permissions: contents: read`) to prevent credential misuse.

### C. Repository Governance
* Command-line audits (`github_governance.py validate`) verify repository structures, PR templates, and CODEOWNERS configurations.
* Automated onboarding templates (`governance/repository-template.yml`) standardize visibility, reviewers, and environment setups.

### D. Migration Engineering
* Simulator (`azure_to_github_migration.py`) reads Azure DevOps configurations, maps policies to GitHub protections, and translates pipelines into GHA workflows.
* Safely marks credentials and secrets as requiring manual creation (`MANUAL_ACTION_REQUIRED`).

### E. Developer Productivity Dashboard
* Python tracking logic aggregates PR cycle times and workflow run times.
* Streamlit web interface visualizes KPIs and monthly metrics.

---

## 🎯 4. Candidate Contribution

* **Full-Stack Implementation**: Designed and wrote the FastAPI web application, tests, and REST API automation scripts.
* **Pipeline Authoring**: Wrote the GitHub Actions CI/CD workflows and reusable workflows.
* **Testing & Quality Assurance**: Implemented the test suite, achieving **94.83%** coverage on application code, and configured linter/formatter compliance (Ruff & Black).
* **Enterprise Analysis & Documentation**: Authored the architecture design, branching strategies, Copilot adoption plans, and rollback procedures.
