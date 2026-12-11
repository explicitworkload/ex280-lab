#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "${ROOT}/lib/common.sh"
require_admin
ensure_namespace ex280-jobs
oclab apply -f "${ROOT}/solutions/12-jobs.yaml"
echo "task 12 applied; wait up to a minute for ex280-tick, then grade"
