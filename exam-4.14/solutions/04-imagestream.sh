#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_namespace e414-images
oclab -n e414-images import-image e414-hello:latest \
  --from=quay.io/openshift/origin-hello-openshift:latest \
  --confirm
oclab apply -f "${LAB}/exam-4.14/solutions/04-from-is.yaml"
oclab -n e414-images set triggers deployment/e414-from-is \
  --from-image=e414-hello:latest \
  -c hello
oclab -n e414-images rollout status deployment/e414-from-is --timeout=300s
echo "task 04 applied"
