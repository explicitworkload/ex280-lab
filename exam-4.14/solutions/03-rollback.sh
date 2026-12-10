#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_namespace e414-release
oclab apply -f "${LAB}/exam-4.14/solutions/03-roll.yaml"
oclab -n e414-release rollout status deployment/e414-roll --timeout=180s
oclab -n e414-release set image deployment/e414-roll \
  hello=quay.io/openshift/origin-hello-openshift:e414-missing-tag
oclab -n e414-release rollout undo deployment/e414-roll
oclab -n e414-release rollout status deployment/e414-roll --timeout=180s
echo "task 03 applied"
