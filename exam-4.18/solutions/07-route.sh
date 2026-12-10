#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
command -v openssl >/dev/null
ensure_project e418-app
oclab apply -f "${LAB}/exam-4.18/solutions/08-hello.yaml"
host="e418-hello.${APPS_DOMAIN}"
workdir="$(mktemp -d /tmp/e418-tls.XXXXXX)"
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout "${workdir}/tls.key" \
  -out "${workdir}/tls.crt" \
  -subj "/CN=${host}" \
  -addext "subjectAltName=DNS:${host}" >/dev/null 2>&1
oclab create route edge e418-hello \
  -n e418-app \
  --service=e418-hello \
  --hostname="${host}" \
  --port=http \
  --cert="${workdir}/tls.crt" \
  --key="${workdir}/tls.key" \
  --insecure-policy=Redirect \
  --dry-run=client -o yaml | oclab apply -f -
rm -rf "${workdir}"
echo "task 07 applied"
