#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_namespace e414-place
oclab apply -f "${LAB}/exam-4.14/solutions/07-place.yaml"
oclab -n e414-place rollout status deployment/e414-place --timeout=180s
echo "task 07 applied"
