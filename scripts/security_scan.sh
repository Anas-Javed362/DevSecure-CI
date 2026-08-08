#!/bin/bash
# Wrapper to trigger python-based security scanner
python "$(dirname "$0")/security_scan.py"
