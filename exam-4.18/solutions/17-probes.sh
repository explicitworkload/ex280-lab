#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_namespace e418-probes
oclab apply -f "${LAB}/exam-4.18/solutions/17-probe.yaml"
oclab -n e418-probes rollout status deployment/e418-probe --timeout=180s
echo "task 17 applied"
