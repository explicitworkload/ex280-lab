#!/usr/bin/env bash
# Answer key for task 01. Appends ex280-htpasswd and keeps any provider already on the cluster.
set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/lib/common.sh"

require_admin
command -v htpasswd >/dev/null

file="$(mktemp /tmp/ex280-htpasswd.XXXXXX)"
write_htpasswd "${file}" \
  "${USER_DEVA}" "${PASS_DEVA_OLD}" \
  "${USER_DEVB}" "${PASS_DEVB}" \
  "${USER_LEAD}" "${PASS_LEAD}"
apply_htpasswd_file "${file}"
rm -f "${file}"

append_htpasswd_provider
restart_oauth
echo "task 01 applied"
