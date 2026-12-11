#!/usr/bin/env bash
# Seeds the broken app for task 14. Re-running restores the broken image and missing key.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${ROOT}/lib/common.sh"
require_admin
oclab apply -f "${ROOT}/tasks/setup/14-broken-app.yaml"
echo "seeded ex280-fix: missing image tag, missing MESSAGE key, image whitespace, and a service account without anyuid"
