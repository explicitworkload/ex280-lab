#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_namespace e414-scale
oclab apply -f "${LAB}/exam-4.14/solutions/02-scale.yaml"
oclab -n e414-scale set resources deployment/e414-scale \
  --requests=cpu=50m,memory=128Mi \
  --limits=cpu=200m,memory=256Mi
oclab -n e414-scale scale deployment/e414-scale --replicas=2
if ! oclab -n e414-scale get hpa e414-scale >/dev/null 2>&1; then
  oclab -n e414-scale autoscale deployment/e414-scale --min=2 --max=3 --cpu-percent=60
fi
oclab -n e414-scale rollout status deployment/e414-scale --timeout=180s
echo "task 02 applied"
