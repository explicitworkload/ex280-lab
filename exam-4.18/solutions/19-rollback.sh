#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_namespace e418-release
oclab apply -f "${LAB}/exam-4.18/solutions/19-roll.yaml"
oclab -n e418-release rollout status deployment/e418-roll --timeout=180s
oclab -n e418-release set image deployment/e418-roll \
  hello=quay.io/openshift/origin-hello-openshift:e418-missing-tag
oclab -n e418-release rollout undo deployment/e418-roll
oclab -n e418-release rollout status deployment/e418-roll --timeout=180s
echo "task 19 applied"
