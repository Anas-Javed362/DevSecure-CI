# Git Branching Strategy

This document details the branch lifecycle, pull request flows, and release tagging patterns implemented in the **DevSecure-CI** platform.

## Branch Lifecycle Model

We follow a structured Git branching strategy to coordinate developments while maintaining production stability:

* **`main` (Production Branch)**:
  * Reflects production code. Direct pushes are disabled.
  * Only accepts merges from pull requests targeted at release tags or hotfixes.
* **`develop` (Integration Branch)**:
  * Used for merging new features.
  * Serves as the pre-production integration layer for automated testing and staging deployments.
* **`feature/*` (Feature Development)**:
  * Branched from `develop`.
  * Used by developers to write individual features. Must merge back into `develop` via pull requests after passing CI gates.
* **`bugfix/*` / `hotfix/*`**:
  * `bugfix/*` branches address non-emergency issues and target `develop`.
  * `hotfix/*` branches address emergency production outages, branch directly off `main`, and merge back into both `main` and `develop`.

---

## Pull Request Review & Merge Gate Flow

```
Feature Branch -> Pull Request -> CI Gate -> Review & Approval -> Merge (Squash) -> Branch Deleted
```

To ensure code quality and governance, the default branch requires:
1. **Automated Validation**: The PR must pass all checks (linter, formatting, unit tests, security scans).
2. **Peer Review**: At least 1 approving review from the designated CODEOWNERS is mandatory.
3. **Squash Merge**: Commits are squashed into a single commit to maintain a clean history.
4. **Automatic Cleanup**: Source branches are automatically deleted upon merge.

---

## Rationale Against Long-Lived Branches

In enterprise environments, maintaining long-lived branches (e.g. multiple active version branches) causes significant operational overhead:
* **Merge Conflicts**: Code diverges over time, leading to complex and error-prone merge conflicts during integration.
* **Delayed Feedback**: Deferring code integration hides compilation or runtime errors, slowing down releases.
* **Security Debt**: Outdated branches miss critical dependency and security updates, introducing security vulnerabilities.
* **Platform standard**: Emphasizing short-lived branches and trunk-based development enables continuous integration (CI) and accelerates software delivery.
