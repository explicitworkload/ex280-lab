#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_namespace e414-data
oclab apply -f "${LAB}/exam-4.14/solutions/05-storage.yaml"
oclab -n e414-data rollout status deployment/e414-web --timeout=300s
echo "task 05 applied"
