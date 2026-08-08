# DevSecOps Scanning Architecture

This guide describes the security scanning tools, permissions, and compliance mechanisms integrated into the **DevSecure-CI** platform.

## Vulnerability Feedback Loop

We enforce security scans at every stage of the lifecycle:

```
[Developer IDE] -> Commit (Secret Scan) -> Pull Request (Bandit + Trivy FS + CodeQL) -> Image Build (Trivy Container + SBOM) -> Release
```

1. **Static Application Security Testing (SAST)**:
   - **Bandit**: Executed on Python source code during the security scan workflow to detect common security errors (such as insecure configurations, SQL injections, or weak crypto).
   - **CodeQL**: Deep code analysis tool that tracks user data flow across inputs and endpoints to detect complex vulnerabilities. Running on schedule and pull requests.
2. **Software Composition Analysis (SCA)**:
   - **Dependabot**: Automatically scans package manifest files (`requirements.txt`, Docker base images, Actions configurations) and generates automated pull requests for outdated or vulnerable packages.
3. **Container Image Scanning**:
   - **Trivy**: Scans both the project filesystem and the compiled Docker image for OS-level and application package vulnerabilities.
4. **Compliance & SBOM**:
   - **Syft**: Automatically compiles a Software Bill of Materials (SBOM) listing all application and system packages, dependencies, and licensing details inside the Docker image.

---

## Least-Privilege Permissions Matrix

To protect workflows from privilege escalation vulnerabilities, we enforce strict, write-prevented defaults:

| Workflow | Job | Contents Permission | Security-Events Permission | Packages Permission | Rationale |
|---|---|---|---|---|---|
| `ci.yml` | `run-ci` | `read` | `none` | `none` | Needs to pull repository contents only. |
| `security.yml` | `run-reusable-scans` | `read` | `write` | `none` | Requires write to publish SARIF data to the GitHub Security Tab. |
| `docker.yml` | `build-image` | `read` | `none` | `write` | Requires write to push target images to GHCR. |
| `release.yml` | `draft-release` | `write` | `none` | `none` | Needs write access to create tag and release notes. |

---

## Secret Scanning Concept & Push Protection

We enforce **GitHub Secret Scanning** and **Push Protection** globally:
* **Push Protection**: Prevents developers from pushing code containing high-confidence secrets (API keys, Private Keys, Personal Access Tokens) to GitHub. It rejects the push at the Git level, forcing developers to clean history before retry.
* **Secret Scanning**: Scans existing repository history for leaked credentials. If a leak is found, it alerts security administrators and can trigger automated rotation integrations (via GitHub Webhooks).
* **Local Checks**: We never hard-code credentials. Environment configurations are read via Pydantic and `.env` variables that are excluded from source control.
