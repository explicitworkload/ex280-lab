#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin

ensure_user() {
  oclab create user "$1" --dry-run=client -o yaml | oclab apply -f -
}

ensure_user e418-builder
ensure_user e418-guest
ensure_project e418-app
oclab adm policy add-role-to-user view e418-guest -n e418-app
oclab adm policy add-role-to-user edit e418-builder -n e418-app
echo "task 04 applied"
