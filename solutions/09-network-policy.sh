#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "${ROOT}/lib/common.sh"
require_admin
oclab apply -f "${ROOT}/solutions/09-network-policy.yaml"
oclab -n ex280-db rollout status deployment/ex280-db --timeout=180s
oclab -n ex280-check rollout status deployment/ex280-client-allow --timeout=180s
oclab -n ex280-check rollout status deployment/ex280-client-deny --timeout=180s
echo "task 09 applied"
