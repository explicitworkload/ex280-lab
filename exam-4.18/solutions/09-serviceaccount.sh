#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_namespace e418-secure
oclab -n e418-secure create serviceaccount e418-worker --dry-run=client -o yaml | oclab apply -f -
oclab -n e418-secure create role e418-pod-reader \
  --verb=get --verb=list --resource=pods \
  --dry-run=client -o yaml | oclab apply -f -
oclab -n e418-secure create rolebinding e418-pod-reader \
  --role=e418-pod-reader \
  --serviceaccount=e418-secure:e418-worker \
  --dry-run=client -o yaml | oclab apply -f -
sa_user="system:serviceaccount:e418-secure:e418-worker"
if ! oclab auth can-i use securitycontextconstraints/anyuid --as="${sa_user}" | grep -q '^yes$'; then
  oclab adm policy add-scc-to-user anyuid -z e418-worker -n e418-secure
fi
oclab apply -f "${LAB}/exam-4.18/solutions/09-worker.yaml"
oclab -n e418-secure rollout status deployment/e418-worker --timeout=180s
echo "task 09 applied"
