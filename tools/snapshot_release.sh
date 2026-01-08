#!/bin/bash
# Snapshot Release Tool
# Creates a git tag for a flight-ready version of an aircraft

if [ -z "$1" ]; then
    echo "Usage: ./tools/snapshot_release.sh <version> <message>"
    echo "Example: ./tools/snapshot_release.sh v1.0.0 'Initial Golden Master'"
    exit 1
fi

VERSION=$1
MESSAGE=$2

# Ensure we are clean
if [[ -n $(git status -s) ]]; then
    echo "Error: Working directory not clean. Commit changes first."
    exit 1
fi

# Run validation before tagging
echo "Running validation..."
python3 tools/dependency_validator.py aircraft/Sandlin_Goat/Sandlin_Goat.acf
if [ $? -ne 0 ]; then
    echo "Error: Validation failed. Cannot snapshot."
    exit 1
fi

# Create tag
echo "Creating release tag: $VERSION"
git tag -a "$VERSION" -m "$MESSAGE"

echo "Snapshot complete: $VERSION"
echo "Audit Log Entry created via Git Tag."
