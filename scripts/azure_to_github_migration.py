import os
import sys
import json
from pathlib import Path

try:
    import yaml
except ImportError:
    # Fallback YAML parser for basic config parsing if pyyaml is not loaded
    class YamlFallback:
        @staticmethod
        def safe_load(stream):
            res = {}
            current_list_name = None
            current_list = []
            for line in stream:
                line = line.split("#")[0].strip()
                if not line:
                    continue
                if line.startswith("-"):
                    item_str = line[1:].strip()
                    if ":" in item_str:
                        k, v = item_str.split(":", 1)
                        k = k.strip().strip("\"'")
                        v = v.strip().strip("\"'")
                        if current_list_name:
                            current_list.append({k: v})
                    else:
                        current_list.append(item_str.strip("\"'"))
                    continue

                if current_list_name and not line.startswith("-"):
                    res[current_list_name] = current_list
                    current_list_name = None
                    current_list = []

                if ":" in line:
                    k, v = line.split(":", 1)
                    k = k.strip().strip("\"'")
                    v = v.strip().strip("\"'")
                    if not v:
                        current_list_name = k
                        current_list = []
                    else:
                        if v.lower() == "true":
                            v = True
                        elif v.lower() == "false":
                            v = False
                        elif v.isdigit():
                            v = int(v)
                        res[k] = v
            if current_list_name:
                res[current_list_name] = current_list
            return res
    yaml = YamlFallback


def load_yaml(file_path):
    if not os.path.exists(file_path):
        print(f"Error: Config file not found at {file_path}")
        sys.exit(1)
    with open(file_path, "r") as f:
        return yaml.safe_load(f)


def generate_gha_workflow(repo_name, pipelines):
    """Generate GHA workflow representation from Azure Pipelines."""
    workflows = {}
    for pipe in pipelines:
        pipe_name = pipe.get("name", "pipeline")
        pipe_path = pipe.get("path", "")
        
        gha_content = f"""# Generated GitHub Actions workflow for {repo_name}
# Migrated from Azure Pipelines: {pipe_name} (path: {pipe_path})

name: Migrated {pipe_name}

on:
  push:
    branches:
      - main
  pull_request:
    branches:
      - main

permissions:
  contents: read

jobs:
  build-and-test:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Code
        uses: actions/checkout@v4

      - name: Setup Environment
        uses: actions/setup-python@v5
        with:
          python-version: '3.12'

      - name: Install Dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt

      - name: Run Build and Test
        run: |
          pytest
"""
        workflows[pipe_name] = gha_content
        
        out_dir = Path("migration/generated_workflows") / repo_name
        out_dir.mkdir(parents=True, exist_ok=True)
        with open(out_dir / f"{pipe_name.lower().replace('-', '_')}_gha.yml", "w") as f:
            f.write(gha_content)
            
    return workflows


def simulate_migration(repos_file, config_file):
    print("Starting Azure DevOps to GitHub Migration Simulator...")
    
    repos_data = load_yaml(repos_file)
    config_data = load_yaml(config_file)
    
    repos = repos_data.get("repositories", [])
    if not repos:
        print("Using built-in sample repositories for simulation...")
        repos = [
            {
                "name": "payment-api",
                "source": "azure-devops",
                "target": "github",
                "default_branch": "main",
                "pipelines": [{"name": "CI-Build", "path": "/pipelines/payment-api-ci.yml", "type": "build"}],
                "variables": [{"name": "SYSTEM_DEBUG", "value": "false"}, {"name": "DB_CONNECTION_STRING", "secret": True}],
                "branch_policies": {"minimum_approvers": 2, "require_build_success": True}
            },
            {
                "name": "customer-service",
                "source": "azure-devops",
                "target": "github",
                "default_branch": "main",
                "pipelines": [{"name": "Service-Main-CI", "path": "/pipelines/customer-service.yml", "type": "build"}],
                "variables": [{"name": "LOG_LEVEL", "value": "info"}],
                "branch_policies": {"minimum_approvers": 1, "require_build_success": False}
            }
        ]
        
    settings = config_data.get("migration_settings", {
        "azure_organization": "metlife-enterprise",
        "github_target_org": "Anas-Javed362",
        "default_runner_group": "self-hosted-runners"
    })
    
    report_items = []
    
    for repo in repos:
        repo_name = repo.get("name")
        print(f"\nProcessing Repository: {repo_name}")
        print(f"  Step 1: Discovering Azure repository '{repo_name}'...")
        print(f"  Step 2: Extracting metadata (default branch: {repo.get('default_branch')})...")
        
        print(f"  Step 3: Branch mapping...")
        branch_mapping = {
            "source_branch": repo.get("default_branch"),
            "target_branch": repo.get("default_branch"),
            "status": "mapped"
        }
        
        print(f"  Step 4: Converting Azure Pipelines to GitHub Actions...")
        generate_gha_workflow(repo_name, repo.get("pipelines", []))
        
        print(f"  Step 5: Mapping governance policies...")
        policies = repo.get("branch_policies", {})
        governance_mapping = {
            "required_approvals": policies.get("minimum_approvers", 1),
            "status_checks": ["build"] if policies.get("require_build_success") else [],
            "protection_status": "mapped"
        }
        
        print(f"  Step 6: Variables and secrets translation...")
        variables_mapped = []
        for var in repo.get("variables", []):
            var_name = var.get("name")
            is_secret = var.get("secret", False)
            dest = "GitHub Secret" if is_secret else "GitHub Variable"
            variables_mapped.append({
                "name": var_name,
                "type": "secret" if is_secret else "variable",
                "destination": dest,
                "status": "MANUAL_ACTION_REQUIRED" if is_secret else "transferred"
            })
            
        print(f"  Step 7: Validating migration plan for {repo_name}...")
        
        warnings = []
        if any(v.get("type") == "secret" for v in variables_mapped):
            warnings.append("Secrets cannot be migrated directly via API. Placeholders created; manual re-entry required in GitHub Secrets.")
            
        report_items.append({
            "source_repository": f"{settings.get('azure_organization')}/{repo_name}",
            "target_repository": f"{settings.get('github_target_org')}/{repo_name}",
            "branch_mapping": branch_mapping,
            "pipeline_mapping": [
                {
                    "azure_pipeline": p.get("name"),
                    "github_workflow": f"Migrated {p.get('name')}",
                    "generated_file": f"migration/generated_workflows/{repo_name}/{p.get('name').lower().replace('-', '_')}_gha.yml"
                } for p in repo.get("pipelines", [])
            ],
            "governance_mapping": governance_mapping,
            "variables_mapping": variables_mapped,
            "status": "SUCCESS",
            "warnings": warnings
        })
        
    final_report = {
        "migration_settings": settings,
        "total_repositories": len(repos),
        "migration_status": "COMPLETED",
        "repositories_report": report_items
    }
    
    report_dir = Path("migration/reports")
    report_dir.mkdir(parents=True, exist_ok=True)
    report_path = report_dir / "migration-report.json"
    
    with open(report_path, "w") as f:
        json.dump(final_report, f, indent=2)
        
    print(f"\nMigration completed. Report written to: {report_path}")
    print(f"Simulated {len(repos)} repositories migrated successfully.")
    
if __name__ == "__main__":
    repos_file = "migration/sample-azure-repositories.yml"
    config_file = "migration/sample-migration-config.yml"
    simulate_migration(repos_file, config_file)
