#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin
command -v htpasswd >/dev/null

file="$(mktemp /tmp/e418-htpasswd.XXXXXX)"
write_htpasswd "${file}" \
  e418-ops 'Ops-pass-1' \
  e418-builder 'Build-pass-1' \
  e418-guest 'Guest-pass-1'
oclab create secret generic e418-htpasswd \
  --from-file=htpasswd="${file}" \
  -n openshift-config \
  --dry-run=client -o yaml | oclab apply -f -
rm -f "${file}"

patch="$(mktemp /tmp/e418-oauth.XXXXXX)"
oclab get oauth cluster -o json | python3 -c '
import json, os, sys
data = json.load(sys.stdin)
keep = os.environ.get("PRESERVE_IDP", "").strip()
original = (data.get("spec") or {}).get("identityProviders") or []
providers = [p for p in original if p.get("name") != "e418-htpasswd"]
if keep and any(p.get("name") == keep for p in original) and not any(p.get("name") == keep for p in providers):
    sys.exit(keep + " was removed from the identity provider list; refusing to patch oauth")
providers.append({
    "name": "e418-htpasswd",
    "mappingMethod": "claim",
    "type": "HTPasswd",
    "htpasswd": {"fileData": {"name": "e418-htpasswd"}},
})
json.dump({"spec": {"identityProviders": providers}}, sys.stdout)
' > "${patch}"
oclab patch oauth cluster --type=merge --patch-file "${patch}"
rm -f "${patch}"
restart_oauth
login_lab_user_retry e418-ops 'Ops-pass-1'
login_lab_user_retry e418-builder 'Build-pass-1'
login_lab_user_retry e418-guest 'Guest-pass-1'
echo "task 02 applied"
