#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
state="${LAB}/exam-4.18/.previous-template"
current="$(oclab get project.config.openshift.io cluster -o jsonpath='{.spec.projectRequestTemplate.name}' 2>/dev/null || true)"
if [[ "${current}" != "e418-project-request" ]]; then
  printf '%s' "${current}" > "${state}"
fi
oclab apply -f "${LAB}/exam-4.18/solutions/15-template.yaml"
oclab patch project.config.openshift.io cluster --type=merge \
  -p '{"spec":{"projectRequestTemplate":{"name":"e418-project-request"}}}'
echo "task 15 applied"
