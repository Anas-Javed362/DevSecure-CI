#!/bin/bash
set -e

if [ -z "$1" ]; then
    echo "Usage: ./release.sh <version> (e.g. v1.0.0)"
    exit 1
fi

VERSION=$1
echo "Drafting release tag $VERSION..."
git tag -a "$VERSION" -m "Release version $VERSION"
echo "Tag $VERSION created locally. Push with: git push origin $VERSION"
