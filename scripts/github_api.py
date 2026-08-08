import argparse
import json
import os
import sys
import urllib.request
import urllib.error


def make_github_request(url, token=None):
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "DevSecure-CI-Automation")
    if token:
        # Strip whitespace/newlines to avoid bad header characters
        clean_token = token.strip()
        req.add_header("Authorization", f"Bearer {clean_token}")

    try:
        with urllib.request.urlopen(req) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        try:
            err_data = json.loads(body)
            msg = err_data.get("message", "HTTP Error")
        except Exception:
            msg = body
        return e.code, {"error": msg}
    except Exception as e:
        return 500, {"error": str(e)}


def main():
    parser = argparse.ArgumentParser(description="GitHub API Client Utility")
    parser.add_argument(
        "--repo",
        help="Target repository (owner/repo)",
        default=os.getenv("GITHUB_REPOSITORY"),
    )
    parser.add_argument(
        "--token",
        help="GitHub Personal Access Token",
        default=os.getenv("GITHUB_TOKEN"),
    )
    parser.add_argument(
        "--action",
        choices=[
            "repo-info",
            "workflows",
            "pulls",
            "branches",
            "releases",
            "actions-runs",
            "security",
        ],
        default="repo-info",
        help="Action to perform",
    )

    args = parser.parse_args()

    if not args.repo:
        print("Error: Repository not specified. Use --repo or set GITHUB_REPOSITORY.")
        sys.exit(1)

    token = args.token
    if not token:
        print("Warning: GITHUB_TOKEN not found. Running in unauthenticated read-only mode.")
        print("Privileged operations (e.g. security scans) will likely fail.")

    base_url = f"https://api.github.com/repos/{args.repo}"

    actions_endpoints = {
        "repo-info": base_url,
        "workflows": f"{base_url}/actions/workflows",
        "pulls": f"{base_url}/pulls",
        "branches": f"{base_url}/branches",
        "releases": f"{base_url}/releases",
        "actions-runs": f"{base_url}/actions/runs",
        "security": f"{base_url}/code-scanning/alerts",
    }

    url = actions_endpoints[args.action]
    print(f"Executing action '{args.action}' on repository '{args.repo}'...")

    status_code, response_data = make_github_request(url, token)

    if status_code == 200:
        print("Success!")
        if args.action == "repo-info":
            print(f"  Name: {response_data.get('full_name')}")
            print(f"  Visibility: {response_data.get('visibility')}")
            print(f"  Stars: {response_data.get('stargazers_count')}")
            print(f"  Default Branch: {response_data.get('default_branch')}")
        elif args.action == "workflows":
            workflows = response_data.get("workflows", [])
            print(f"  Found {len(workflows)} workflows:")
            for w in workflows:
                print(
                    f"    - {w.get('name')} (path: {w.get('path')}, state: {w.get('state')})"
                )
        elif args.action == "pulls":
            print(f"  Found {len(response_data)} open pull requests:")
            for pr in response_data[:5]:
                print(
                    f"    - #{pr.get('number')} '{pr.get('title')}' by {pr.get('user', {}).get('login')}"
                )
        elif args.action == "branches":
            print(f"  Branches list:")
            for b in response_data:
                print(
                    f"    - {b.get('name')} (commit SHA: {b.get('commit', {}).get('sha')})"
                )
        elif args.action == "releases":
            print(f"  Found {len(response_data)} releases:")
            for rel in response_data[:5]:
                print(f"    - {rel.get('name')} ({rel.get('tag_name')})")
        elif args.action == "actions-runs":
            runs = response_data.get("workflow_runs", [])
            print(f"  Found {len(runs)} workflow runs:")
            for run in runs[:5]:
                print(
                    f"    - Run #{run.get('run_number')} ({run.get('name')}): status={run.get('status')}, conclusion={run.get('conclusion')}"
                )
        elif args.action == "security":
            print(
                f"  Code scanning alerts retrieved. Count: {len(response_data) if isinstance(response_data, list) else 0}"
            )
    else:
        print(f"Failed with status code: {status_code}")
        print(f"Error Details: {response_data.get('error')}")
        if status_code in (401, 403):
            print("Please check your GITHUB_TOKEN permissions.")
        # Exit with 0 if unauthenticated 404 (private repo or read failure), otherwise 1
        sys.exit(0 if (status_code == 404 and not token) else 1)


if __name__ == "__main__":
    main()
