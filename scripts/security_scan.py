import subprocess
import sys
import shutil
import os
import importlib.util


def check_tool(name):
    # Check if package is importable (python tools)
    if name in ("bandit", "semgrep"):
        try:
            return importlib.util.find_spec(name) is not None
        except Exception:
            return False
    # Check PATH and virtualenv
    if shutil.which(name) is not None:
        return True
    venv_dir = os.environ.get("VIRTUAL_ENV", ".venv")
    if sys.platform == "win32":
        path = os.path.join(venv_dir, "Scripts", f"{name}.exe")
    else:
        path = os.path.join(venv_dir, "bin", name)
    return os.path.exists(path)


def run_scan():
    print("==================================================")
    print(" DevSecure-CI Local Security Scan Tool")
    print("==================================================")
    
    # Use sys.executable to run virtualenv packages reliably
    tools = {
        "bandit": {
            "cmd": [sys.executable, "-m", "bandit", "-r", "src/"],
            "install": "pip install bandit",
            "critical": True,
        },
        "semgrep": {
            "cmd": [sys.executable, "-m", "semgrep", "--config=auto", "src/"],
            "install": "pip install semgrep",
            "critical": False,
        },
        "trivy": {
            "cmd": ["trivy", "fs", "."],
            "install": "Download from: https://github.com/aquasecurity/trivy/releases",
            "critical": False,
        },
        "syft": {
            "cmd": ["syft", ".", "-o", "spdx-json"],
            "install": "Download from: https://github.com/anchore/syft/releases",
            "critical": False,
        },
    }
    
    failures = 0
    missing_tools = []
    
    for name, info in tools.items():
        print(f"\nChecking for security tool: {name.upper()}")
        if check_tool(name):
            print(f"-> {name.upper()} is available. Running scan...")
            try:
                result = subprocess.run(info["cmd"], capture_output=True, text=True)
                print(result.stdout)
                if result.stderr:
                    print(f"[{name.upper()} Stderr]:\n{result.stderr}")
                
                if result.returncode != 0:
                    print(f"[FAIL] {name.upper()} scan found potential vulnerabilities (exit code: {result.returncode})")
                    if info["critical"]:
                        failures += 1
                else:
                    print(f"[PASS] {name.upper()} scan passed!")
            except Exception as e:
                print(f"[FAIL] Error running {name.upper()}: {e}")
                failures += 1
        else:
            print(f"[WARN] {name.upper()} is NOT installed on this machine.")
            print(f"   How to install: {info['install']}")
            missing_tools.append(name)
            
    print("\n==================================================")
    print(" Security Scan Summary")
    print("==================================================")
    print(f"Scans completed with critical failures: {failures}")
    if missing_tools:
        print(f"Missing (skipped) tools: {', '.join(missing_tools)}")
        print("Note: In the GitHub Actions workflow, these tools are fully pre-configured.")
        
    if failures > 0:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    run_scan()
