.PHONY: setup test lint security build run all

setup:
	python -m venv .venv
	.venv/bin/pip install -r requirements.txt
	.venv/bin/pip install pyyaml

test:
	.venv/bin/pytest --cov=src/devsecure_api --cov-report=term-missing

lint:
	.venv/bin/ruff check src/
	.venv/bin/black --check src/ tests/

security:
	python scripts/security_scan.py

build:
	docker build -t devsecure-api:latest .

run:
	.venv/bin/python -m uvicorn devsecure_api.main:app --host 0.0.0.0 --port 8000

all: lint test security
