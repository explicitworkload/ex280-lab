#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
oclab apply -f "${LAB}/exam-4.18/solutions/12-operator.yaml"
echo "task 12 applied; grade 12-installed after the CSV is Succeeded"
