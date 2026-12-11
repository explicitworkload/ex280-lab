#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "${ROOT}/lib/common.sh"
require_admin
ensure_namespace ex280-fix
oclab adm policy add-scc-to-user anyuid system:serviceaccount:ex280-fix:ex280-fix-runner
oclab apply -f "${ROOT}/solutions/14-fix.yaml"
oclab -n ex280-fix rollout status deployment/ex280-app --timeout=180s
oclab -n ex280-fix rollout status deployment/ex280-app-space --timeout=180s
oclab -n ex280-fix rollout status deployment/ex280-app-scc --timeout=180s
echo "task 14 repaired"
echo "events:"
oclab -n ex280-fix get events --sort-by=.lastTimestamp | tail -n 15
