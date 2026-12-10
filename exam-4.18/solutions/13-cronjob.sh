#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_namespace e418-jobs
oclab apply -f "${LAB}/exam-4.18/solutions/13-cronjob.yaml"
echo "task 13 applied"
