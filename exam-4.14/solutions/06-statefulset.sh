#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_namespace e414-data
oclab apply -f "${LAB}/exam-4.14/solutions/06-statefulset.yaml"
oclab -n e414-data rollout status statefulset/e414-db --timeout=300s
echo "task 06 applied"
