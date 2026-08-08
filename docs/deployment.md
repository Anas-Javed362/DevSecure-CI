# Cloud Deployment & Environment Promotion Guide

This guide details how the **DevSecure-CI** deployment architecture maps to AWS, Azure, and Google Cloud (GCP) environments using GitHub Actions and GitHub Environments.

## Conceptual Cloud Integration Architecture

GitHub Actions connects to cloud environments securely without long-lived credentials using **OpenID Connect (OIDC)** federated trust:

```
[GitHub Action Runner] -> Requests OIDC Token -> [Cloud IAM Role] -> Returns Temp Session Credentials -> [Deploys to Cloud (ECS/AKS/GKE)]
```

* **AWS Integration**:
  - The runner requests a temporary AWS session via OIDC (`aws-actions/configure-aws-credentials`).
  - Container images are pushed to **Amazon ECR**, and deployments are triggered on **Amazon ECS** or **EKS**.
* **Azure Integration**:
  - The runner authenticates via OIDC (`azure/login` with Azure Active Directory credentials).
  - Images are pushed to **Azure Container Registry (ACR)**, and deployments are promoted to **Azure Kubernetes Service (AKS)**.
* **GCP Integration**:
  - The runner authenticates via OIDC (`google-github-actions/auth` and Workload Identity Federation).
  - Images are pushed to **Artifact Registry**, and deployed to **Google Kubernetes Engine (GKE)** or **Cloud Run**.

---

## Environment Promotion Lifecycle

We define three logical deployment environments in GitHub:

1. **Development (`dev`)**:
   - Automatically triggered on push to `develop`.
   - Used for immediate developer verification.
2. **Staging (`staging`)**:
   - Automatically triggered on merge to `main`.
   - Runs integration and smoke tests.
3. **Production (`production`)**:
   - Triggered after staging verification passes.
   - Requires manual approval from the platform operations team.

---

## Environment Protection Rules

To prevent unauthorized production deployments, the `production` environment is protected with these rules:
* **Required Reviewers**: Deployments are blocked until approved by at least one member of the platform administration team.
* **Deployment Branches**: Only the `main` branch can deploy to `production`.
* **Wait Timer**: A configurable delay can be added to stagger deployments across regions.
