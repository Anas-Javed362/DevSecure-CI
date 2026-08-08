# CI/CD Modernization Strategy

This document details the CI/CD platform design, reusable workflow architecture, caching rules, and artifact handling policies established for **DevSecure-CI**.

## Reusable Workflows vs. Main Pipelines

To maintain modularity and ease updates across hundreds of enterprise codebases, we separate the execution trigger from the build execution details:

* **Main Workflows (`.github/workflows/*.yml`)**: Simple triggers configured with event bindings (`push`, `pull_request`), matrix structures, and target parameters.
* **Reusable Workflows (`.github/workflows/reusable-*.yml`)**: Centralised, template-driven job suites declared with `workflow_call`. Changes made to a reusable workflow immediately roll out to all referencing pipelines.

```
Main Repository Workflow (ci.yml)
           |
           v (workflow_call)
Reusable Python CI Workflow (reusable-python-ci.yml)
 ├── 1. Setup Python & Pip Cache
 ├── 2. Install dependencies
 ├── 3. Run Ruff Linter
 ├── 4. Run Black Formatter check
 └── 5. Run Pytest & Generate Coverage
```

---

## Caching Strategy

Pip dependency installations are cached via `actions/setup-python@v5` using `cache: 'pip'`.
This caches the global pip download directory, speeding up job executions by bypassing internet downloads for package repeats.

### Cache Invalidation Rules
1. **Requirements Changes**: A hash key is generated from the content of `requirements.txt`. Any change to this file invalidates the cache, prompting a clean dependency download:
   ```yaml
   key: ${{ runner.os }}-pip-${{ hashFiles('requirements.txt') }}
   ```
2. **OS/Platform Shifts**: The runner OS is prefixed to the cache key, preventing cross-platform cache corruption.

---

## Artifact Lifecycle & Retention Policy

Artifacts are generated during different pipeline stages to ensure compliance and support auditing:

| Artifact Name | Generating Workflow | Purpose | Retention |
|---|---|---|---|
| `coverage-report` | `reusable-python-ci` | Quality gate validation & PR coverage reports | 14 Days |
| `bandit-results` | `reusable-security-scan` | Static application security testing audit logs | 14 Days |
| `trivy-fs-results` | `reusable-security-scan` | Infrastructure and vulnerability file system logs | 14 Days |
| `sbom-report` | `reusable-docker-build` | Software Bill of Materials (compliance auditing) | 30 Days |
| `trivy-image-results` | `reusable-docker-build` | Container vulnerability tracking logs | 14 Days |

> [!TIP]
> Setting explicit, short retention days (e.g., 14 days) prevents storage bloat in high-volume enterprise organizations, saving infrastructure costs. Only release-bound artifacts (like SBOMs) require longer retention (30+ days).
