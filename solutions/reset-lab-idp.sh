#!/usr/bin/env bash
# Removes identity provider ex280-htpasswd. Leaves every other provider in place.
# Usage: EX280_RESET_IDP=yes ./solutions/reset-lab-idp.sh
set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/lib/common.sh"

if [[ "${EX280_RESET_IDP:-}" != "yes" ]]; then
  echo "Set EX280_RESET_IDP=yes to remove provider ex280-htpasswd. Other providers stay." >&2
  exit 2
fi
require_admin
remove_htpasswd_provider
restart_oauth
echo "lab HTPasswd provider removed; secret ${HTPASSWD_SECRET} was left in ${HTPASSWD_NAMESPACE}"
