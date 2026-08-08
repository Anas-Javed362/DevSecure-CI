# Deployment Rollback Strategy

This document details the container tagging rules, health check validation policies, and recovery actions used to handle deployment failures on the **DevSecure-CI** platform.

## Image Versioning & Promotion

We enforce strict semantic versioning tags (`vMajor.Minor.Patch`) coupled with commit SHAs to guarantee deployment traceability:

```
[Tag: v1.1.2] + [SHA: a1b2c3d] -> Build Image -> ECR/GHCR Registry -> Deploy
```

* **Dynamic Tagging**: Every build is tagged with the Git commit SHA (`sha-a1b2c3d`) and the branch/release tag name (e.g. `v1.1.2`).
* **Tag Immutability**: Production image tags are set to immutable in the registry to prevent overwriting deployed versions.

---

## Rollback Procedures

If a deployment fails health checks, we roll back to the previously verified image tag:

### 1. Automated Kubernetes Rollback (GKE/AKS/EKS)
Kubernetes handles rolling updates with readiness checks. If the new pod fails checks, Kubernetes halts the rollout and keeps the old pods running:
```bash
kubectl rollout undo deployment/devsecure-api -n production
```

### 2. Manual Container Rollback (Docker)
In a standalone Docker host environment:
1. Identify the previous working image version using Git history or deployment logs:
   ```bash
   docker ps -a
   # Identify that devsecure-api:1.1.0 was working and 1.1.1 is failing
   ```
2. Stop and remove the failing container:
   ```bash
   docker stop devsecure-api && docker rm devsecure-api
   ```
3. Rerun the previous working container version:
   ```bash
   docker run -d -p 8000:8000 --name devsecure-api --restart unless-stopped devsecure-api:1.1.0
   ```
4. Verify the container health:
   ```bash
   curl -f http://localhost:8000/health
   ```

---

## Health Check Failure Resolution

If a health check fails:
1. **Circuit Breaking**: The ingress controller stops routing traffic to the failing pod/container.
2. **Notification**: The deployment job status is updated to `failed` in the GitHub deployments tab, and slack/email alerts are sent to the on-call engineering team.
3. **Log Retrieval**: Retrieve logs from the failing container to diagnose the error:
   ```bash
   docker logs devsecure-api
   ```
