#!/usr/bin/env bash
# Answer key for task 03.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "${ROOT}/lib/common.sh"

require_admin
ensure_project "${PROJECT_SHOP}"
oclab apply -f "${ROOT}/solutions/03-self-service.yaml"
oclab label namespace "${PROJECT_SHOP}" "ex280.lab/quota-group=${GROUP_DEVELOPERS}" --overwrite
oclab patch project.config.openshift.io cluster --type=merge \
  -p '{"spec":{"projectRequestTemplate":{"name":"ex280-project-request"}}}'
echo "task 03 applied"
