# Developer Productivity & DORA Metrics Guide

This guide details the framework, DORA metrics, and dashboard architecture implemented to drive continuous improvement in developer workflows.

## The DORA Metrics Framework

We track four core metrics defined by the DevOps Research and Assessment (DORA) group to measure software delivery performance:

| DORA Metric | Definition | DevSecure-CI Tracking | Enterprise Target |
|---|---|---|---|
| **Deployment Frequency** | How often code is successfully deployed to production. | Tracked via production deployment events. | Multiple times per day / week |
| **Lead Time for Changes** | Time it takes for a commit to go from code check-in to production. | Computed as Pull Request Cycle Time (hours). | < 24 Hours |
| **Change Failure Rate** | Percentage of deployments causing production failures. | Tracked as the ratio of failed deployments. | < 5% |
| **Failed Deployment Rate** | Failure rate of CI/CD pipelines. | Tracked as the workflow success/failure rate. | < 5% |

---

## Metric Aggregation Architecture

Our metrics aggregation pipeline collects, parses, and visualizes developer activity:

```
GitHub Webhooks/API -> scripts/productivity_metrics.py -> metrics/productivity-report.json -> Streamlit Dashboard
```

1. **Extraction (`productivity_metrics.py`)**: Queries the GitHub REST API to retrieve pull request lead times, review durations, workflow execution times, and status results.
2. **Persistence**: Saves the aggregated metrics to JSON and CSV formats for historical tracking.
3. **Visualization (`productivity_dashboard.py`)**: A Streamlit application that renders interactive KPI cards and trend charts.

---

## Metrics-Driven Continuous Improvement

Aggregated metrics help teams identify workflow bottlenecks:
* **High PR Cycle Time**: Indicates code reviews are taking too long or pull requests are too large. Solution: Encourage smaller PRs and automate review assignments.
* **High Pipeline Duration**: Indicates bloated CI stages. Solution: Implement caching, run tests in parallel, or optimize build steps.
* **Low Success Rate**: Indicates unstable code on integration branches. Solution: Mandate local test execution before pushing changes.
