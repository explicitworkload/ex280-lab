#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
command -v helm >/dev/null
ensure_namespace e418-helm
helm upgrade --install e418-web "${LAB}/exam-4.18/solutions/14-chart" \
  --namespace e418-helm \
  --kube-context "${CLUSTER_CONTEXT}"
oclab -n e418-helm rollout status deployment/e418-web --timeout=180s
echo "task 14 applied"
