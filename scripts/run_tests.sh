#!/bin/bash
set -e
echo "Running DevSecure-CI test suite with coverage..."
pytest --cov=src/devsecure_api --cov=scripts --cov-report=term-missing --cov-report=html
