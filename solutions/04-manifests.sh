#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "${ROOT}/lib/common.sh"
require_admin
ensure_project "${PROJECT_SHOP}"
oclab apply -f "${ROOT}/solutions/04-hello.yaml"
oclab -n "${PROJECT_SHOP}" patch route ex280-hello --type=merge \
  -p "{\"spec\":{\"host\":\"ex280-hello.${APPS_DOMAIN}\"}}"
oclab -n "${PROJECT_SHOP}" rollout status deployment/ex280-hello --timeout=180s
echo "task 04 applied"
