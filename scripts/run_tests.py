import subprocess
import sys


def main():
    print("Running DevSecure-CI test suite with coverage via Python runner...")
    cmd = [
        "pytest",
        "--cov=src/devsecure_api",
        "--cov=scripts",
        "--cov-report=term-missing",
        "--cov-report=html",
    ]
    try:
        result = subprocess.run(cmd, check=False)
        sys.exit(result.returncode)
    except FileNotFoundError:
        print(
            "Error: 'pytest' command not found. Please ensure your virtual environment is active and packages are installed."
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
