#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "${ROOT}/lib/common.sh"
require_admin
ensure_project "${PROJECT_SHOP}"
oclab apply -k "${ROOT}/solutions/06-kustomize/overlay"
oclab -n "${PROJECT_SHOP}" patch route ex280-hello --type=merge \
  -p "{\"spec\":{\"host\":\"ex280-hello.${APPS_DOMAIN}\"}}"
oclab -n "${PROJECT_SHOP}" rollout status deployment/ex280-hello --timeout=180s
echo "task 06 applied"
