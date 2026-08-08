# Contributing to DevSecure-CI

Thank you for contributing to **DevSecure-CI**! This guide outlines our development workflow and review gates.

## Development Workflow

1. Fork the repository and create a new branch (`feature/your-feature` or `bugfix/your-fix`).
2. Implement your code additions or configuration fixes.
3. Validate your code locally:
   - Lint checks: `make lint`
   - Test suite: `make test`
   - Security scan: `make security`
4. Commit your additions using Conventional Commits:
   - `feat: ...` for features.
   - `fix: ...` for bug fixes.
   - `docs: ...` for documentation updates.
   - `chore: ...` for pipeline updates.
5. Push to your branch and open a Pull Request targeting `develop`.

## Review Gates

Every Pull Request must pass the following checks before merging to integration:
* **CI Matrix Gate**: Code must compile and pass all tests under Python 3.11 and 3.12.
* **Test Coverage**: Test coverage for target application code must meet or exceed **90%**.
* **Governance Check**: Codeowners reviews and pull request approvals are required.
