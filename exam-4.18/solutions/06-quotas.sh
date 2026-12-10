#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
ensure_project e418-app
oclab apply -f "${LAB}/exam-4.18/solutions/06-quota.yaml"
echo "task 06 applied"
