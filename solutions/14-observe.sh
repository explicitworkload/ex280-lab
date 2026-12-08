#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "${ROOT}/lib/common.sh"
require_admin
ensure_namespace ex280-fix
oclab apply -f "${ROOT}/solutions/14-fix.yaml"
oclab -n ex280-fix rollout status deployment/ex280-app --timeout=180s
echo "task 14 repaired"
echo "events:"
oclab -n ex280-fix get events --sort-by=.lastTimestamp | tail -n 15
