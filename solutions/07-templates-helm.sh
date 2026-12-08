#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "${ROOT}/lib/common.sh"
require_admin
command -v helm >/dev/null
ensure_project "${PROJECT_SHOP}"
ensure_namespace ex280-helm

oclab apply -f "${ROOT}/solutions/07-template.yaml"
oclab process -n "${PROJECT_SHOP}" ex280-template NAME=ex280-from-template REPLICAS=1 | oclab apply -f -
oclab -n "${PROJECT_SHOP}" rollout status deployment/ex280-from-template --timeout=180s

helm upgrade --install ex280-web "${ROOT}/solutions/07-chart" \
  --kube-context "${CLUSTER_CONTEXT}" \
  -n ex280-helm
oclab -n ex280-helm rollout status deployment/ex280-web --timeout=180s
echo "task 07 applied"
