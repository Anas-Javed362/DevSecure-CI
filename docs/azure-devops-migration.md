# Azure DevOps to GitHub Migration Guide

This guide details the mappings, architecture, and migration procedures required to migrate repositories, pipelines, and settings from Azure DevOps to GitHub Enterprise.

## Azure DevOps vs. GitHub Equivalents

| Azure DevOps Feature | GitHub Enterprise Equivalent | Migration Strategy |
|---|---|---|
| **Azure Repos** | **GitHub Repositories** | Git migration preserving history via `git clone --mirror`. |
| **Azure Pipelines** | **GitHub Actions** | Convert YAML pipelines to GHA workflows using migration utilities (e.g. GitHub Actions Importer) and reusable templates. |
| **Variable Groups** | **GitHub Variables & Secrets** | Map plain-text parameters to repository/organization variables. Secrets must be re-entered. |
| **Service Connections** | **OIDC & GitHub Secrets** | Establish OpenID Connect (OIDC) roles with cloud providers (AWS, Azure, GCP) to eliminate long-lived passwords. |
| **Branch Policies** | **Branch Protection & Rulesets** | Map branch permissions, required reviewer counts, and mandatory status checks. |
| **Azure Artifacts** | **GitHub Packages / GHCR** | Migrate npm, NuGet, maven, or Docker artifacts to GitHub Package Registry. |
| **Build Agents** | **GitHub Runners** | Migrate to GitHub-hosted or self-hosted runner groups. |

---

## 10-Step Migration Execution Strategy

We follow a systematic migration lifecycle to minimize disruption and maintain policy standards:

```
[1. Inventory] -> [2. Dependency Analysis] -> [3. Git History] -> [4. Pipeline Conversion] -> [5. Secret Configuration] -> [6. Security Setup] -> [7. Branch Policies] -> [8. Dry Run] -> [9. Cutover] -> [10. Post-Migration Audit]
```

1. **Discovery & Inventory**: Run scans across the Azure DevOps organization to identify active repositories, active pipelines, variables, and stale assets.
2. **Dependency Analysis**: Identify code dependencies, shared pipeline templates, and cross-repo triggers.
3. **Git History Migration**: Perform a bare clone of the Azure repository and push it directly to the target GitHub repository:
   ```bash
   git clone --mirror <Azure-Repo-URL>
   cd <Repo-Name>.git
   git push --mirror <GitHub-Repo-URL>
   ```
4. **Pipeline Conversion**: Convert Azure Pipelines YAML configurations to GitHub Actions workflows, mapping tasks to equivalent actions.
5. **Secret and Variable Setup**: Create required variables and environment-scoped targets. Re-key secrets and credentials.
6. **Security Configurations**: Enable CodeQL analysis, Dependabot, and Secret Scanning Push Protection on the target repository.
7. **Branch Protection**: Apply organization policy rules (enforcing CODEOWNERS reviews and CI checks on the default branch).
8. **Dry-Run Validation**: Run end-to-end integration and compile tests in the new repository.
9. **Final Cutover**: Set the Azure DevOps repository to read-only mode, perform a final sync of tags/branches, and transition developers to the GitHub repository.
10. **Post-Migration Audit**: Verify that all audit logs, team memberships, and repository settings comply with enterprise specifications.
