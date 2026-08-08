@echo off
if "%1"=="" goto help
if "%1"=="setup" goto setup
if "%1"=="test" goto test
if "%1"=="lint" goto lint
if "%1"=="security" goto security
if "%1"=="build" goto build
if "%1"=="run" goto run
if "%1"=="all" goto all

:help
echo DevSecure-CI Windows Make Wrapper
echo Usage: make ^<target^>
echo Available targets:
echo   setup    - Initialize virtual environment and install packages
echo   test     - Run unit and integration test suite
echo   lint     - Run Ruff and Black style checks
echo   security - Run local vulnerability scans
echo   build    - Compile Docker container image
echo   run      - Start local FastAPI development server
echo   all      - Run lint, test, and security targets
goto end

:setup
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\pip install pyyaml
goto end

:test
.venv\Scripts\pytest --cov=src/devsecure_api --cov-report=term-missing
goto end

:lint
.venv\Scripts\ruff check src/
.venv\Scripts\black --check src/ tests/
goto end

:security
.venv\Scripts\python scripts\security_scan.py
goto end

:build
docker build -t devsecure-api:latest .
goto end

:run
.venv\Scripts\python -m uvicorn devsecure_api.main:app --host 0.0.0.0 --port 8000
goto end

:all
call :lint
call :test
call :security
goto end

:end
