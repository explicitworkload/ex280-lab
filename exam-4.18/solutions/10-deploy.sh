#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_project e418-app
oclab apply -f "${LAB}/exam-4.18/solutions/08-hello.yaml"
oclab -n e418-app scale deployment/e418-hello --replicas=2
oclab -n e418-app rollout status deployment/e418-hello --timeout=180s
echo "task 10 applied"
