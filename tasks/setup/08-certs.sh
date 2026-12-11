#!/usr/bin/env bash
# Writes tls.crt and tls.key for task 08 and resets the edge route without them.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
# shellcheck disable=SC1091
source "${ROOT}/lib/common.sh"
require_admin

host="ex280-hello-tls.${APPS_DOMAIN}"
dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout "${dir}/tls.key" -out "${dir}/tls.crt" \
  -subj "/CN=${host}" \
  -addext "subjectAltName=DNS:${host}" >/dev/null 2>&1

oclab apply -f - <<EOF
apiVersion: route.openshift.io/v1
kind: Route
metadata:
  name: ex280-hello-tls
  namespace: ex280-shop
spec:
  host: ${host}
  to:
    kind: Service
    name: ex280-hello
  port:
    targetPort: http
  tls:
    termination: edge
    insecureEdgeTerminationPolicy: Redirect
EOF

echo "wrote ${dir}/tls.crt and ${dir}/tls.key"
echo "route ex280-hello-tls is edge and has no custom certificate yet"
