# Self-Hosted Runner Strategy & Operations Guide

This guide details the administration, isolation, scaling, and security patterns designed for self-hosted runner infrastructure.

## Runner Comparison

| Runner Type | Management | Network Access | Speed & Resources | Use Case |
|---|---|---|---|---|
| **GitHub-Hosted** | Fully Managed by GitHub | Public Internet only. | Standard virtual machines. | Standard public builds, open-source compliance checks. |
| **Self-Hosted** | User Managed (VMs/Kubernetes) | Can access internal networks, VPCs, and databases safely. | Customizable (high-CPU/GPU/RAM). | Enterprise builds requiring private database access or network isolation. |

---

## Scaling & Lifecycle

To ensure security and prevent workspace contamination between runs, we enforce an **ephemeral scaling model** using Docker/Kubernetes (e.g., Action Runner Controller - ARC):

```
GitHub Event -> ARC Controller -> Spawn Ephemeral Runner -> Execute Job -> Destroy Pod/Container
```

1. **Ephemeral Execution**: Each job runs on a clean, single-use container/VM.
2. **Auto-scaling**: The number of runner instances scales dynamically based on the queue depth of the workflow jobs.
3. **Workspace Cleanup**: Once a job finishes, the runner is automatically deregistered and the container is destroyed, preventing data leaks between jobs.

---

## Runner Security & Isolation Policies

Self-hosted runners pose security risks if compromised, as they can access internal networks. We enforce these security policies:
* **Network Isolation**: Runners are placed in restricted subnets (VPCs) with no direct access to internal databases unless explicitly allowed.
* **Non-Root Execution**: Runner agent processes run as a non-privileged user.
* **Runner Groups**: Repositories are grouped into Runner Groups (e.g. `financial-apps`, `public-apps`). Private networks are only accessible by runners in trusted groups.

---

## Conceptual Workflow Runner Selection

The following sample workflow demonstrates targeting internal, self-hosted runner groups using labels:

```yaml
name: Internal Enterprise Build

on:
  push:
    branches: [ main ]

jobs:
  internal-build:
    name: Build on Self-Hosted VM
    # Targets trusted runners using labels
    runs-on: [self-hosted, linux, secure-vpc]
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Database Connection Test
        run: |
          echo "Connecting to internal databases in private VPC..."
          # Self-hosted runners can resolve private DNS names
          ping -c 3 internal-db.enterprise.local
```
