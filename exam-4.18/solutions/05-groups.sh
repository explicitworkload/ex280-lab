#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin

ensure_user() {
  oclab create user "$1" --dry-run=client -o yaml | oclab apply -f -
}

ensure_group() {
  local group="$1"
  shift
  if oclab get group "${group}" >/dev/null 2>&1; then
    oclab adm groups add-users "${group}" "$@"
  else
    oclab adm groups new "${group}" "$@"
  fi
}

ensure_user e418-builder
ensure_user e418-guest
ensure_project e418-front
ensure_project e418-back
ensure_group e418-developers e418-guest
ensure_group e418-leads e418-builder
oclab adm policy add-role-to-group edit e418-developers -n e418-front
oclab adm policy add-role-to-group admin e418-leads -n e418-front
oclab adm policy add-role-to-group admin e418-leads -n e418-back
echo "task 05 applied"
