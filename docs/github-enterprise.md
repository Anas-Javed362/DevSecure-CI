# GitHub Enterprise Administration & Governance Guide

This document details the administrative controls, repository onboarding procedures, and governance standards designed to manage a GitHub Enterprise organization.

## Repository Onboarding & Lifecycle

To ensure consistency across hundreds of repositories, onboarding is automated:
1. **Self-Service Onboarding**: Developers draft a repository specification using `repository-template.yml`.
2. **Onboarding Execution**: The `github_governance.py` CLI script validates the parameters, creates the target repository in the designated organization, configures branch permissions, and registers deployment environments.
3. **Template Inheritance**: Every onboarded Python service includes the `.github/workflow-templates/` presets to guarantee compliance with the Center of Excellence (COE) specifications from day one.

---

## Enterprise Access & Permission Model

We enforce strict role-based access controls (RBAC) integrated with Identity Providers (IdP) via SAML/OIDC:

```
[Identity Provider Group] -> SAML Sync -> [GitHub Org Team] -> Role Association -> [Repository]
```

* **Administrator**: Platform/Security Engineers managing core settings, runner configurations, and repository compliance.
* **Maintainer**: Project leads managing repository settings, issues, PR merges, and project boards.
* **Write (Developer)**: Engineers pulling/pushing code, creating branches, opening pull requests, and triggering manual actions.
* **Read**: Auditors and cross-functional teams reviewing code or tracking issues.

---

## Action Execution Policies

To mitigate supply chain risks, third-party Actions are heavily restricted:
* **Allowed Actions Policy**: Configured to "selected actions", restricting execution to official `actions/*` workflows, verified partners (e.g. `docker/*`, `aquasecurity/*`), and internally vetted/published Actions.
* **Fork Policies**: Workflows are disabled on public repository forks to prevent malicious code execution or secret extraction attempts from pull requests.

---

## Audit Logs & Security Information Management

* **Audit Log Streaming**: GitHub Enterprise logs (actor, action, repository, IP address, timestamp) are streamed to a central SIEM (e.g., Splunk or Azure Sentinel) for real-time threat detection.
* **API Compliance Checks**: The automated `github_governance.py validate` tool is run continuously or as part of compliance audits to detect policy drift, flagging repositories that do not comply with branch protections or CODEOWNERS reviews.
