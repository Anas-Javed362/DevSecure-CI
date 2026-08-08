# GitHub Actions Workflow Standards

This document establishes the GitHub Center of Excellence (COE) standards for pipeline naming, security permissions, caching, and runner target selections.

## Workflow Naming Conventions

* **Workflows**: Standard lowercase separated by hyphens (e.g. `ci.yml`, `security.yml`, `developer-productivity.yml`).
* **Reusable Workflows**: Prefixed with `reusable-` (e.g. `reusable-python-ci.yml`, `reusable-security-scan.yml`).
* **Workflow Names**: Descriptive, sentence-cased names (e.g. `name: CI Pipeline`, `name: Reusable Python CI`).

---

## Action Version Pinning Policy

To prevent supply chain attacks and unexpected pipeline breaks, all third-party Actions must be version-pinned using commit SHAs rather than mutable tags:

* **Insecure**: `uses: actions/checkout@v4` (Mutable tags can be modified by repository maintainers).
* **Secure (Enterprise Standard)**:
  ```yaml
  uses: actions/checkout@b4ffde65f46336ab88eb53be808477a3936bae11 # v4.1.1
  ```

---

## Mandatory Pipeline Stages

Every enterprise application pipeline must implement these stages:

1. **Verify**: Run linters, formatting compliance checks, and unit tests.
2. **Scan**: Perform dependency vulnerability scans and SAST analysis.
3. **Build**: Compile container images and publish SBOM metadata.
4. **Deploy**: Deploy to staging, execute smoke tests, and deploy to production after manual approval.

---

## Cache Validation Guidelines

* **Dependency Cache**: Always cache dependencies using official Actions (e.g. `actions/setup-python` pip cache).
* **Docker Layer Cache**: Use registry-backed caching (`type=registry`) to speed up builds:
  ```yaml
  cache-from: type=gha
  cache-to: type=gha,mode=max
  ```

---

## Approval Gate Policy

* **Staging Promotions**: Merges to `main` auto-deploy to the `staging` environment.
* **Production Promotions**: Promotions to `production` require approval from at least 1 member of the platform administration team.
