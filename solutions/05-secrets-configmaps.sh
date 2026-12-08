#!/usr/bin/env bash
set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/lib/common.sh"
require_admin
ensure_project "${PROJECT_SHOP}"

oclab -n "${PROJECT_SHOP}" create configmap ex280-hello-config \
  --from-literal=GREETING=welcome \
  --dry-run=client -o yaml | oclab apply -f -
oclab -n "${PROJECT_SHOP}" create secret generic ex280-hello-secret \
  --from-literal=APP_TOKEN=lab-token-280 \
  --dry-run=client -o yaml | oclab apply -f -

oclab -n "${PROJECT_SHOP}" set env deployment/ex280-hello --from=configmap/ex280-hello-config
oclab -n "${PROJECT_SHOP}" set env deployment/ex280-hello --from=secret/ex280-hello-secret
oclab -n "${PROJECT_SHOP}" set volume deployment/ex280-hello \
  --add --overwrite --name=ex280-config \
  --type=configmap --configmap-name=ex280-hello-config \
  --mount-path=/etc/ex280/config
oclab -n "${PROJECT_SHOP}" set volume deployment/ex280-hello \
  --add --overwrite --name=ex280-secret \
  --type=secret --secret-name=ex280-hello-secret \
  --mount-path=/etc/ex280/secret
oclab -n "${PROJECT_SHOP}" rollout status deployment/ex280-hello --timeout=180s
echo "task 05 applied"
