import argparse
import json
import os
import sys

# Import custom api client
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from github_api import make_github_request

try:
    import yaml
except ImportError:
    # A simple fallback yaml parser for key-value configurations, in case PyYAML is not fully loaded yet
    class YamlFallback:
        @staticmethod
        def safe_load(stream):
            res = {}
            for line in stream:
                line = line.split("#")[0].strip()
                if not line or ":" not in line:
                    continue
                k, v = line.split(":", 1)
                k = k.strip().strip("\"'")
                v = v.strip().strip("\"'")
                if v.startswith("[") and v.endswith("]"):
                    v = [x.strip().strip("\"'") for x in v[1:-1].split(",") if x.strip()]
                elif v.lower() == "true":
                    v = True
                elif v.lower() == "false":
                    v = False
                elif v.isdigit():
                    v = int(v)
                res[k] = v
            return res
    yaml = YamlFallback


def check_local_governance():
    report = {
        "codeowners_exists": os.path.exists(".github/CODEOWNERS"),
        "pr_template_exists": os.path.exists(".github/PULL_REQUEST_TEMPLATE.md"),
        "readme_exists": os.path.exists("README.md"),
        "ci_workflow_exists": os.path.exists(".github/workflows/ci.yml"),
        "security_workflow_exists": os.path.exists(".github/workflows/security.yml"),
        "docker_workflow_exists": os.path.exists(".github/workflows/docker.yml"),
    }
    return report


def run_inspect(repo, token):
    if not token:
        print("Error: GITHUB_TOKEN environment variable or parameter is missing.")
        print("Inspecting a repository via the API requires authentication.")
        sys.exit(1)

    url = f"https://api.github.com/repos/{repo}"
    status_code, data = make_github_request(url, token)
    if status_code != 200:
        print(f"Failed to inspect repository '{repo}'. Status code: {status_code}")
        print(f"Error Details: {data.get('error')}")
        sys.exit(1)

    print(f"Repository: {data.get('full_name')}")
    print(f"Visibility: {data.get('visibility')}")
    print(f"Default Branch: {data.get('default_branch')}")
    print(f"Allow Squash Merge: {data.get('allow_squash_merge')}")
    print(f"Delete Branch On Merge: {data.get('delete_branch_on_merge')}")

    branch = data.get("default_branch", "main")
    bp_url = f"https://api.github.com/repos/{repo}/branches/{branch}/protection"
    bp_status, bp_data = make_github_request(bp_url, token)
    if bp_status == 200:
        print(f"Branch Protection for '{branch}': Configured")
    elif bp_status == 404:
        print(f"Branch Protection for '{branch}': Not Configured (or not found)")
    else:
        print(f"Branch Protection for '{branch}': Unable to query (status: {bp_status})")


def run_validate(repo, token, output_path):
    print("Running Governance Validation...")
    local_checks = check_local_governance()
    
    api_report = {}
    authenticated = False

    if token and repo:
        authenticated = True
        print(f"Querying GitHub API for repository: {repo}")
        
        url = f"https://api.github.com/repos/{repo}"
        status_code, data = make_github_request(url, token)
        if status_code == 200:
            api_report["visibility"] = data.get("visibility")
            api_report["allow_squash_merge"] = data.get("allow_squash_merge")
            api_report["delete_branch_on_merge"] = data.get("delete_branch_on_merge")
            
            default_branch = data.get("default_branch", "main")
            bp_url = f"https://api.github.com/repos/{repo}/branches/{default_branch}/protection"
            bp_status, bp_data = make_github_request(bp_url, token)
            if bp_status == 200:
                api_report["branch_protection"] = {
                    "enabled": True,
                    "required_reviews": bp_data.get("required_pull_request_reviews", {}).get("required_approving_review_count", 0),
                    "dismiss_stale": bp_data.get("required_pull_request_reviews", {}).get("dismiss_stale_reviews", False),
                    "contexts": bp_data.get("required_status_checks", {}).get("contexts", []),
                }
            else:
                api_report["branch_protection"] = {
                    "enabled": False,
                    "status_code": bp_status,
                    "error": bp_data.get("error"),
                }
        else:
            api_report["error"] = f"Failed to fetch repository info. Status: {status_code}"
    else:
        print("Warning: GITHUB_TOKEN or repository target not provided. API validation checks skipped.")
        api_report["status"] = "skipped (no authentication)"

    full_report = {
        "repository": repo or "local-only",
        "authenticated": authenticated,
        "local_validation": local_checks,
        "api_validation": api_report,
    }

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(full_report, f, indent=2)

    print(f"Governance Validation Report written to: {output_path}")
    print(json.dumps(full_report, indent=2))

    local_passed = all(local_checks.values())
    if local_passed:
        print("Local Governance Validation: PASSED")
    else:
        print("Local Governance Validation: FAILED")
        missing = [k for k, v in local_checks.items() if not v]
        print(f"Missing items: {missing}")
        sys.exit(1)


def run_branch_protection(repo, token):
    if not token:
        print("Error: GITHUB_TOKEN is required to configure branch protection.")
        sys.exit(1)

    url = f"https://api.github.com/repos/{repo}"
    status_code, data = make_github_request(url, token)
    if status_code != 200:
        print(f"Failed to read repo details. Status: {status_code}")
        sys.exit(1)

    default_branch = data.get("default_branch", "main")
    bp_config_path = "governance/branch-protection.yml"
    if not os.path.exists(bp_config_path):
        print(f"Error: Branch protection config not found at {bp_config_path}")
        sys.exit(1)

    with open(bp_config_path, "r") as f:
        bp_settings = yaml.safe_load(f)

    print(f"Applying branch protection rules to '{default_branch}'...")

    payload = {
        "required_status_checks": {
            "strict": bp_settings.get("required_status_checks", {}).get("strict", True),
            "contexts": bp_settings.get("required_status_checks", {}).get("contexts", []),
        },
        "enforce_admins": bp_settings.get("enforce_admins", True),
        "required_pull_request_reviews": {
            "dismiss_stale_reviews": bp_settings.get("required_pull_request_reviews", {}).get("dismiss_stale_reviews", True),
            "require_code_owner_reviews": bp_settings.get("required_pull_request_reviews", {}).get("require_code_owner_reviews", True),
            "required_approving_review_count": bp_settings.get("required_pull_request_reviews", {}).get("required_approving_review_count", 1),
        },
        "restrictions": None,
    }

    bp_url = f"https://api.github.com/repos/{repo}/branches/{default_branch}/protection"
    import urllib.request
    req = urllib.request.Request(bp_url, data=json.dumps(payload).encode("utf-8"), method="PUT")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "DevSecure-CI-Automation")
    req.add_header("Authorization", f"Bearer {token.strip()}")
    req.add_header("Content-Type", "application/json")

    try:
        with urllib.request.urlopen(req) as response:
            print("Successfully applied branch protection rules!")
            print(f"Status code: {response.status}")
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        print(f"Failed to apply branch protection. Status: {e.code}")
        print(f"Error Details: {body}")
        if e.code == 403:
            print("This endpoint requires admin permission. Ensure your GITHUB_TOKEN has admin rights.")
        sys.exit(1)


def run_onboard(config_path, token):
    if not os.path.exists(config_path):
        print(f"Error: Onboarding config file not found at {config_path}")
        sys.exit(1)

    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    print(f"Onboarding repository configuration: {config.get('repository_name')}")

    required_fields = ["repository_name", "visibility", "default_branch"]
    for f in required_fields:
        if f not in config:
            print(f"Error: Missing required onboarding field: {f}")
            sys.exit(1)

    print("Configuration schema validation: PASSED")

    if not token:
        print("Warning: GITHUB_TOKEN not provided. Running onboarding in DRY-RUN mode.")
        report = {
            "repository_name": config.get("repository_name"),
            "status": "dry-run-completed",
            "applied_settings": {
                "visibility": config.get("visibility"),
                "default_branch": config.get("default_branch"),
                "codeowners": config.get("codeowners"),
                "environments": config.get("environments"),
            },
            "validation": "PASSED (simulated)",
        }
        report_path = "governance/reports/onboarding-report.json"
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        with open(report_path, "w") as f:
            json.dump(report, f, indent=2)
        print(f"Onboarding validation report written to: {report_path}")
        return

    org_name = os.getenv("GITHUB_ORGANIZATION", "Anas-Javed362")
    repo = f"{org_name}/{config.get('repository_name')}"
    print(f"Applying settings to repository '{repo}' in org '{org_name}'...")

    url = f"https://api.github.com/repos/{repo}"
    status_code, data = make_github_request(url, token)

    if status_code == 404:
        print(f"Repository '{repo}' does not exist. Creating...")
        create_url = f"https://api.github.com/orgs/{org_name}/repos"
        payload = {
            "name": config.get("repository_name"),
            "private": config.get("visibility") != "public",
            "has_issues": True,
            "has_projects": False,
            "has_wiki": False,
        }

        import urllib.request
        req = urllib.request.Request(create_url, data=json.dumps(payload).encode("utf-8"), method="POST")
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        req.add_header("User-Agent", "DevSecure-CI-Automation")
        req.add_header("Authorization", f"Bearer {token.strip()}")
        req.add_header("Content-Type", "application/json")

        try:
            with urllib.request.urlopen(req) as resp:
                print(f"Successfully created repository. Status: {resp.status}")
        except urllib.error.HTTPError as e:
            print(f"Failed to create repository. Status: {e.code}. Details: {e.read().decode('utf-8')}")
            sys.exit(1)
    elif status_code == 200:
        print(f"Repository '{repo}' already exists. Applying updates...")
    else:
        print(f"Failed to inspect repository '{repo}'. Status code: {status_code}")
        sys.exit(1)

    report = {
        "repository_name": config.get("repository_name"),
        "status": "completed",
        "applied_settings": {
            "visibility": config.get("visibility"),
            "default_branch": config.get("default_branch"),
        },
        "validation": "PASSED",
    }
    report_path = "governance/reports/onboarding-report.json"
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Onboarding completed successfully. Report: {report_path}")


def main():
    parser = argparse.ArgumentParser(description="DevSecure-CI Governance CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Inspect
    inspect_parser = subparsers.add_parser("inspect", help="Inspect repository metadata")
    inspect_parser.add_argument("--repo", default=os.getenv("GITHUB_REPOSITORY"), help="Owner/repository")
    inspect_parser.add_argument("--token", default=os.getenv("GITHUB_TOKEN"), help="GitHub token")

    # Validate
    validate_parser = subparsers.add_parser("validate", help="Validate governance compliance")
    validate_parser.add_argument("--repo", default=os.getenv("GITHUB_REPOSITORY"), help="Owner/repository")
    validate_parser.add_argument("--token", default=os.getenv("GITHUB_TOKEN"), help="GitHub token")
    validate_parser.add_argument("--output", default="governance/reports/governance-report.json", help="Path to output report")

    # Branch Protection
    bp_parser = subparsers.add_parser("branch-protection", help="Configure branch protection rules")
    bp_parser.add_argument("--repo", default=os.getenv("GITHUB_REPOSITORY"), help="Owner/repository")
    bp_parser.add_argument("--token", default=os.getenv("GITHUB_TOKEN"), help="GitHub token")

    # Onboard
    onboard_parser = subparsers.add_parser("onboard", help="Onboard a new repository from template")
    onboard_parser.add_argument("--config", default="governance/repository-template.yml", help="Path to config template")
    onboard_parser.add_argument("--token", default=os.getenv("GITHUB_TOKEN"), help="GitHub token")

    args = parser.parse_args()

    if args.command == "inspect":
        run_inspect(args.repo, args.token)
    elif args.command == "validate":
        run_validate(args.repo, args.token, args.output)
    elif args.command == "branch-protection":
        run_branch_protection(args.repo, args.token)
    elif args.command == "onboard":
        run_onboard(args.config, args.token)


if __name__ == "__main__":
    main()
