# Enterprise DevOps & DevSecOps Interview Guide

This guide contains answers to standard interview questions concerning the architecture, governance, and automation strategies implemented in this repository.

---

## 1. What problem does this project solve?
In large organization environments, teams often manage CI/CD pipelines and security integrations in silos. This results in configuration drift, inconsistent security compliance gates, and slower repository onboarding. **DevSecure-CI** addresses these challenges by implementing:
* **Workflow Standardisation**: Reusable Action pipelines that enforce uniform build, lint, and security compliance steps.
* **Governance Automation**: Policy-as-code validations (`github_governance.py`) to audit settings and prevent direct branch pushes.
* **Migration Pipelines**: Automated translation of legacy pipelines (Azure DevOps to GitHub Actions).
* **Analytics Tracking**: Collection of pipeline duration and DORA metrics onto a Streamlit dashboard.

---

## 2. Why GitHub Actions?
GitHub Actions integrates CI/CD directly into the developer workflow. Key advantages include:
* **Repository Proximity**: Workflows are stored alongside application code in `.github/workflows/`, simplifying configuration changes via pull requests.
* **Ecosystem and Community**: Access to a large library of pre-built Actions (checkout, setup, docker, etc.) from verified creators.
* **Unified Security Control**: Direct integration with GitHub's native security features (Secret Scanning, CodeQL, Dependabot).

---

## 3. Why reusable workflows?
Reusable workflows (`workflow_call`) allow organization administrators to declare standard build, test, and container release pipelines in a single repository. Individual developer repositories then call these templates.
* **Modularity**: Changes made to a reusable workflow immediately roll out to all consumer repositories, avoiding the need to update hundreds of YAML files manually.
* **Security Control**: Security and compliance checks are locked into the templates, preventing individual teams from bypassing scans.

---

## 4. What is GitHub Enterprise governance?
GitHub Enterprise governance involves defining and enforcing standards for security, compliance, access control, and automation across an organization:
* **Policy Enforcement**: Using organization policies to restrict allowed Actions, enforce default branch names, and mandate security features.
* **Compliance Auditing**: Continuously validating repository compliance against policies (like CODEOWNERS files and status checks) using tools like our `github_governance.py` script.

---

## 5. How does branch protection work?
Branch protection rules block direct commits to primary branches, protecting production code:
* **Code Review Gates**: Requiring at least 1 approval from a designated reviewer before merging.
* **Required Status Checks**: Mandating that linting, testing, and vulnerability scans pass before code is merged.
* **Commit History Rules**: Blocking force-pushes and deletions to keep a clean commit history.

---

## 6. Why CodeQL?
CodeQL is GitHub's semantic analysis engine. It treats source code as a database and runs queries to identify common vulnerabilities:
* **Data Flow Analysis**: Tracks untrusted input across code paths to detect injection flaws or cross-site scripting (XSS).
* **Security Integration**: Automatically publishes results to the repository's Security tab as SARIF reports, allowing developers to review vulnerabilities during PR checks.

---

## 7. Why Trivy?
Trivy is a scanner for vulnerability detection:
* **Filesystem Scans**: Audits the workspace for outdated OS or language packages containing known CVEs.
* **Image Scans**: Analyzes Docker layers to identify packages containing critical vulnerabilities, blocking insecure containers from deploying.

---

## 8. Why SBOM?
A Software Bill of Materials (SBOM) is a structured manifest listing all packages, dependencies, and metadata inside a container.
* **Supply Chain Auditing**: Provides a clear record of third-party software, helping security teams quickly identify if a newly disclosed vulnerability (like Log4j) affects their environments.
* **Compliance**: We use Syft to generate SPDX-compliant SBOM reports as build artifacts.

---

## 9. Why Dependabot?
Dependabot automatically scans dependency manifest files (e.g. `requirements.txt`, Dockerfiles, Actions version tags) for vulnerabilities and outdated versions:
* **Vulnerability Monitoring**: Alerts administrators when a dependency contains a CVE.
* **Automated Patching**: Generates pull requests to update vulnerable packages to safe versions. We configure updates weekly via `.github/dependabot.yml`.

---

## 10. How does repository onboarding work?
Onboarding is automated via policy-as-code templates:
1. Developers define project metadata in `governance/repository-template.yml` (visibility, status checks, CODEOWNERS, environments).
2. The `github_governance.py onboard` command validates the parameters, creates the repository, and applies settings via the GitHub API, reducing onboarding times from days to minutes.

---

## 11. How does the GitHub API automation work?
Our Python automation scripts communicate with the GitHub REST API using the standard library's `urllib` package to avoid external dependencies.
* **Safe Authentication**: The scripts authenticate via an environment-provided `GITHUB_TOKEN`, masking credentials from logs.
* **Safe Mode/Dry-Run**: The scripts support dry-run parameters to validate configurations locally when API tokens are missing.

---

## 12. How does Azure DevOps migration work?
Our migration tool `azure_to_github_migration.py` automates the translation of legacy settings:
1. **Discovery**: Parses repository metadata from `migration/sample-azure-repositories.yml`.
2. **Translation**: Maps branch policies to GitHub protections, maps variables, and converts pipeline configurations into GitHub Actions YAML workflows.
3. **Audit Logging**: Dumps the migration status and warning flags into `migration/reports/migration-report.json`.

---

## 13. What cannot be automated?
* **Secrets Migration**: Credentials, certificates, and secrets cannot be extracted from Azure DevOps or written directly to GitHub due to encryption gates. Secret migration is flagged as `MANUAL_ACTION_REQUIRED`.
* **SAML Sync Mapping**: Team memberships matching SAML groups require manual configuration within the Identity Provider (IdP).

---

## 14. How would this scale to 100+ repositories?
* **Centralised Reusable Pipelines**: Store reusable workflows in a central, read-only `.github` repository. Individual repositories then reference them using `@version-tag`.
* **Organization Rulesets**: Apply branch protections at the organization level to automatically enforce status checks across all repositories, removing the need to configure branch protection for each repo individually.

---

## 15. GitHub-hosted vs. self-hosted runners?
* **GitHub-Hosted**: Low maintenance, automatically updated, but has public internet-only access.
* **Self-Hosted**: Customizable hardware (high CPU/RAM), placed in private VPCs to safely access internal databases. Ephemeral runner containers are destroyed after each run to prevent state pollution.

---

## 16. How would you secure runners?
* **VPC Isolation**: Place runners in private subnets with no inbound access.
* **Ephemeral Mode**: Run agents in ephemeral mode (`--once`) so the container is destroyed immediately after completing a job.
* **Runner Groups**: Restrict runner usage to specific, trusted repositories using organization-level runner groups.

---

## 17. How would you handle secrets?
* **OIDC Integration**: Authenticate with cloud providers using OpenID Connect (OIDC) rather than storing long-lived credentials.
* **Environment Secrets**: Restrict secrets to specific deployment environments (e.g. `production`) requiring approval reviews.
* **Safe Injection**: Pass secrets to scripts as environment variables rather than command-line arguments to prevent leakage in process logs.

---

## 18. How would you implement rollback?
* **Semantic Tagging**: Tag container images with the git commit SHA and release versions.
* **Automated Undo**: On deployment health check failures, trigger rollback commands to restore the previous working tag:
  ```bash
  docker run -d -p 8000:8000 --name devsecure-api devsecure-api:<previous-version>
  ```
  This strategy is documented in `docs/rollback.md`.

---

## 19. How would you measure developer productivity?
We track DORA metrics (Deployment Frequency, Lead Time, Change Failure Rate, and Pipeline Durations):
* **Collection**: Run `scripts/productivity_metrics.py` to extract PR cycle times and workflow durations.
* **Visualization**: Render these metrics onto an interactive Streamlit dashboard (`dashboard/productivity_dashboard.py`).

---

## 20. How would you introduce Copilot responsibly?
* **Corporate Policy**: Enable organizational policies to block suggestions matching public code to avoid IP licensing risks.
* **Developer Training**: Instruct teams on prompting guidelines, writing secure unit tests, and verifying suggestions.
* **Validation Gating**: Treat Copilot code as untrusted, requiring peer reviews and CI checks to merge suggestions. This workflow is documented in `docs/copilot-adoption.md`.
