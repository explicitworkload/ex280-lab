#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_namespace e418-data
oclab apply -f "${LAB}/exam-4.18/solutions/22-statefulset.yaml"
oclab -n e418-data rollout status statefulset/e418-db --timeout=300s
echo "task 22 applied"
