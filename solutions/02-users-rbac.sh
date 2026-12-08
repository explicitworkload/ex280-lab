#!/usr/bin/env bash
# Answer key for task 02. Creates users by logging in, then deletes ex280-temp.
set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/lib/common.sh"

require_admin
require_htpasswd_provider
command -v htpasswd >/dev/null
ensure_project "${PROJECT_SHOP}"

file="$(mktemp /tmp/ex280-htpasswd.XXXXXX)"
write_htpasswd "${file}" \
  "${USER_DEVA}" "${PASS_DEVA_NEW}" \
  "${USER_DEVB}" "${PASS_DEVB}" \
  "${USER_LEAD}" "${PASS_LEAD}" \
  "${USER_TEMP}" "${PASS_TEMP}"
apply_htpasswd_file "${file}"
rm -f "${file}"
restart_oauth

login_lab_user_retry "${USER_TEMP}" "${PASS_TEMP}"
oclab delete user "${USER_TEMP}" --ignore-not-found
oclab delete identity "${HTPASSWD_IDP}:${USER_TEMP}" --ignore-not-found

file="$(mktemp /tmp/ex280-htpasswd.XXXXXX)"
write_htpasswd "${file}" \
  "${USER_DEVA}" "${PASS_DEVA_NEW}" \
  "${USER_DEVB}" "${PASS_DEVB}" \
  "${USER_LEAD}" "${PASS_LEAD}"
apply_htpasswd_file "${file}"
rm -f "${file}"
restart_oauth

if login_lab_user "${USER_DEVA}" "${PASS_DEVA_OLD}"; then
  echo "old password for ${USER_DEVA} still works" >&2
  exit 1
fi
echo "old password for ${USER_DEVA} was rejected"
login_lab_user_retry "${USER_DEVA}" "${PASS_DEVA_NEW}"
login_lab_user_retry "${USER_DEVB}" "${PASS_DEVB}"
login_lab_user_retry "${USER_LEAD}" "${PASS_LEAD}"

if oclab get group "${GROUP_DEVELOPERS}" >/dev/null 2>&1; then
  oclab adm groups add-users "${GROUP_DEVELOPERS}" "${USER_DEVA}" "${USER_DEVB}"
else
  oclab adm groups new "${GROUP_DEVELOPERS}" "${USER_DEVA}" "${USER_DEVB}"
fi
if oclab get group "${GROUP_LEADS}" >/dev/null 2>&1; then
  oclab adm groups add-users "${GROUP_LEADS}" "${USER_LEAD}"
else
  oclab adm groups new "${GROUP_LEADS}" "${USER_LEAD}"
fi

oclab adm policy add-role-to-group edit "${GROUP_DEVELOPERS}" -n "${PROJECT_SHOP}"
oclab adm policy add-role-to-group admin "${GROUP_LEADS}" -n "${PROJECT_SHOP}"
echo "task 02 applied"
