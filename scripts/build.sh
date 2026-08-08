#!/bin/bash
set -e
echo "Building DevSecure API production Docker image..."
docker build -t devsecure-api:latest .
