#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
oclab apply -f "${LAB}/exam-4.18/solutions/11-network-policy.yaml"
oclab -n e418-api rollout status deployment/e418-api --timeout=180s
oclab -n e418-client rollout status deployment/e418-client-allow --timeout=180s
oclab -n e418-client rollout status deployment/e418-client-deny --timeout=180s
echo "task 11 applied"
