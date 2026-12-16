#!/bin/bash
set -e

if ! command -v helm &> /dev/null; then
    echo "Error: Helm is not installed."
    exit 1
fi

RELEASE_NAME="webapp"
NAMESPACE="rnz0a6"
CHART_PATH="./helm/webapp"

echo "Deploying/upgrading Helm release '$RELEASE_NAME' in namespace '$NAMESPACE'..."
helm upgrade --install "$RELEASE_NAME" "$CHART_PATH" \
  --namespace "$NAMESPACE" \
  --create-namespace

echo ""
echo "Helm release status:"
helm status "$RELEASE_NAME" -n "$NAMESPACE"
