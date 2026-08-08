# GitHub Governance Automation & COE Standards

This guide explains the implementation of automated repository governance, onboarding configs, and how they map to an enterprise GitHub Center of Excellence (COE).

## The GitHub Center of Excellence (COE) Model

An enterprise COE defines the standards, tools, templates, and guardrails for code management, testing, and deployment:
* **Standardization**: Reduces developer overhead by providing reusable, pre-approved workflow templates.
* **Compliance Gates**: Automatically verifies repository compliance using governance engines.
* **Self-Service Onboarding**: Enables developers to spawn compliant repositories using templates without waiting for manual IT approval.

---

## Governance Policy Configuration Files

Compliance policies are defined as code in the `/governance` directory:

1. **Branch Protection (`branch-protection.yml`)**:
   - Mandates that the `main` branch require at least 1 approving review from a codeowner.
   - Enforces strict status checks (e.g. CI matrix testing, security scanning, container scans) before code merges.
2. **Repository Config (`repository-policy.yml`)**:
   - Prohibits merge commits to keep a clean commit history.
   - Restricts repository visibility and mandates native security scans (push protection, dependabot).
3. **Actions Limit (`actions-policy.yml`)**:
   - Locks action executions to verified and official plugins.

---

## Command-Line Usage

The `scripts/github_governance.py` script provides the governance command-line interface:

### 1. Compliance Validation
```bash
python scripts/github_governance.py validate
```
This runs local checks (verifying files like `CODEOWNERS`, `PULL_REQUEST_TEMPLATE.md`, and workflow configurations exist) and queries the GitHub API if a token is configured. It outputs a full compliance report at `governance/reports/governance-report.json`.

### 2. Automated Repository Onboarding
```bash
python scripts/github_governance.py onboard --config governance/repository-template.yml
```
This parses the onboarding template (`repository-template.yml`), validates the schema, creates the target repository in the GitHub organization (or mocks it locally in dry-run mode), and enforces policy compliance.
