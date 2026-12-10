#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_namespace e418-data
oclab apply -f "${LAB}/exam-4.18/solutions/21-storage.yaml"
oclab -n e418-data rollout status deployment/e418-web --timeout=300s
echo "task 21 applied"
