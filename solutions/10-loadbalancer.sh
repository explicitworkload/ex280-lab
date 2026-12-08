#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "${ROOT}/lib/common.sh"
require_admin
ensure_namespace ex280-tcp
oclab apply -f "${ROOT}/solutions/10-loadbalancer.yaml"
oclab -n ex280-tcp rollout status deployment/ex280-tcp --timeout=180s
echo "task 10 applied; wait for status.loadBalancer.ingress before grading"
