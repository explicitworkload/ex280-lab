#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_namespace e414-probes
oclab apply -f "${LAB}/exam-4.14/solutions/01-probe.yaml"
oclab -n e414-probes rollout status deployment/e414-probe --timeout=180s
echo "task 01 applied"
