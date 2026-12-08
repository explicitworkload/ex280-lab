#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "${ROOT}/lib/common.sh"
require_admin
ensure_namespace ex280-secure

oclab -n ex280-secure create serviceaccount ex280-worker --dry-run=client -o yaml | oclab apply -f -
oclab -n ex280-secure create role ex280-pod-reader \
  --verb=get --verb=list --resource=pods \
  --dry-run=client -o yaml | oclab apply -f -
oclab -n ex280-secure create rolebinding ex280-pod-reader \
  --role=ex280-pod-reader \
  --serviceaccount=ex280-secure:ex280-worker \
  --dry-run=client -o yaml | oclab apply -f -
oclab -n ex280-secure create secret generic ex280-app-secret \
  --from-literal=TOKEN=ex280-lab-token \
  --dry-run=client -o yaml | oclab apply -f -

sa_user="system:serviceaccount:ex280-secure:ex280-worker"
if ! oclab auth can-i use securitycontextconstraints/anyuid --as="${sa_user}" | grep -q '^yes$'; then
  oclab adm policy add-scc-to-user anyuid -z ex280-worker -n ex280-secure
fi

oclab apply -f "${ROOT}/solutions/11-worker.yaml"
oclab -n ex280-secure rollout status deployment/ex280-worker --timeout=180s
echo "task 11 applied"
echo "can-i get pods: $(oclab auth can-i get pods -n ex280-secure --as="${sa_user}")"
echo "can-i delete pods: $(oclab auth can-i delete pods -n ex280-secure --as="${sa_user}")"
