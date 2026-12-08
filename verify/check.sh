#!/usr/bin/env bash
# Read-only grader. Every run pins --context from cluster.env and checks rhbk first.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck disable=SC1091
source "${ROOT}/cluster.env"

if ! command -v oc >/dev/null 2>&1; then
  echo "oc is not on PATH" >&2
  exit 2
fi
if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 is not on PATH" >&2
  exit 2
fi
if ! oc config get-contexts -o name | grep -Fxq "${CLUSTER_CONTEXT}"; then
  echo "kube context from cluster.env was not found: ${CLUSTER_CONTEXT}" >&2
  exit 2
fi

echo "Grading with context ${CLUSTER_CONTEXT}"
exec python3 "${ROOT}/verify/grade.py" "$@"
