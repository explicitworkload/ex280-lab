#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_namespace e418-images
oclab -n e418-images import-image e418-hello:latest \
  --from=quay.io/openshift/origin-hello-openshift:latest \
  --confirm
oclab apply -f "${LAB}/exam-4.18/solutions/20-from-is.yaml"
oclab -n e418-images set triggers deployment/e418-from-is \
  --from-image=e418-hello:latest \
  -c hello
oclab -n e418-images rollout status deployment/e418-from-is --timeout=300s
echo "task 20 applied"
