#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_namespace e418-place
oclab apply -f "${LAB}/exam-4.18/solutions/23-place.yaml"
oclab -n e418-place rollout status deployment/e418-place --timeout=180s
echo "task 23 applied"
