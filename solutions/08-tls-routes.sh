#!/usr/bin/env bash
set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/lib/common.sh"
require_admin
command -v openssl >/dev/null
ensure_project "${PROJECT_SHOP}"

host="ex280-hello-tls.${APPS_DOMAIN}"
workdir="$(mktemp -d /tmp/ex280-tls.XXXXXX)"
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout "${workdir}/tls.key" \
  -out "${workdir}/tls.crt" \
  -subj "/CN=${host}" \
  -addext "subjectAltName=DNS:${host}" >/dev/null 2>&1
oclab create route edge ex280-hello-tls \
  -n "${PROJECT_SHOP}" \
  --service=ex280-hello \
  --hostname="${host}" \
  --port=http \
  --cert="${workdir}/tls.crt" \
  --key="${workdir}/tls.key" \
  --insecure-policy=Redirect \
  --dry-run=client -o yaml | oclab apply -f -
rm -rf "${workdir}"
echo "task 08 applied"
echo "default ingress controller:"
oclab get ingresscontroller default -n openshift-ingress-operator \
  -o jsonpath='domain={.status.domain}{"\n"}publishing={.status.endpointPublishingStrategy.type}{"\n"}'
echo
