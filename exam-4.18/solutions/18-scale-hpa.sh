#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_namespace e418-scale
oclab apply -f "${LAB}/exam-4.18/solutions/18-scale.yaml"
oclab -n e418-scale set resources deployment/e418-scale \
  --requests=cpu=50m,memory=128Mi \
  --limits=cpu=200m,memory=256Mi
oclab -n e418-scale scale deployment/e418-scale --replicas=2
if ! oclab -n e418-scale get hpa e418-scale >/dev/null 2>&1; then
  oclab -n e418-scale autoscale deployment/e418-scale --min=2 --max=3 --cpu-percent=60
fi
oclab -n e418-scale rollout status deployment/e418-scale --timeout=180s
echo "task 18 applied"
