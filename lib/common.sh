#!/usr/bin/env bash
# Shared helpers for answer keys and the broken-app setup.
# The grader does not source this file.

_LIB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LAB_ROOT="$(cd "${_LIB_DIR}/.." && pwd)"
# shellcheck disable=SC1091
source "${LAB_ROOT}/cluster.env"
export CLUSTER_CONTEXT API APPS_DOMAIN PRESERVE_IDP LAB_PREFIX

oclab() {
  oc --context "${CLUSTER_CONTEXT}" "$@"
}

require_admin() {
  local who
  who="$(oclab whoami)"
  if [[ "${who}" != "admin" ]]; then
    echo "run this as admin (whoami=${who})" >&2
    exit 1
  fi
}

require_rhbk() {
  oclab get oauth cluster -o json | python3 -c '
import json, os, sys
data = json.load(sys.stdin)
name = os.environ.get("PRESERVE_IDP", "rhbk")
providers = (data.get("spec") or {}).get("identityProviders") or []
match = [p for p in providers if p.get("name") == name and p.get("type") == "OpenID"]
if not match:
    sys.exit(name + " OpenID provider is missing; refusing to change oauth")
'
}

append_htpasswd_provider() {
  require_rhbk
  local patch
  patch="$(mktemp /tmp/ex280-oauth.XXXXXX)"
  oclab get oauth cluster -o json | python3 -c '
import json, os, sys
data = json.load(sys.stdin)
keep = os.environ["PRESERVE_IDP"]
providers = (data.get("spec") or {}).get("identityProviders") or []
providers = [p for p in providers if p.get("name") != "ex280-htpasswd"]
if not any(p.get("name") == keep and p.get("type") == "OpenID" for p in providers):
    sys.exit(keep + " OpenID provider is missing; refusing to patch oauth")
providers.append({
    "name": "ex280-htpasswd",
    "mappingMethod": "claim",
    "type": "HTPasswd",
    "htpasswd": {"fileData": {"name": "ex280-htpasswd"}},
})
json.dump({"spec": {"identityProviders": providers}}, sys.stdout)
' > "${patch}"
  oclab patch oauth cluster --type=merge --patch-file "${patch}"
  rm -f "${patch}"
  echo "oauth identity providers:"
  oclab get oauth cluster -o jsonpath='{range .spec.identityProviders[*]}{.name}{" "}{.type}{"\n"}{end}'
  echo
}

remove_htpasswd_provider() {
  require_rhbk
  local patch
  patch="$(mktemp /tmp/ex280-oauth.XXXXXX)"
  oclab get oauth cluster -o json | python3 -c '
import json, os, sys
data = json.load(sys.stdin)
keep = os.environ["PRESERVE_IDP"]
providers = (data.get("spec") or {}).get("identityProviders") or []
kept = [p for p in providers if p.get("name") != "ex280-htpasswd"]
if not any(p.get("name") == keep and p.get("type") == "OpenID" for p in kept):
    sys.exit(keep + " OpenID provider is missing; refusing to patch oauth")
if len(kept) == len(providers):
    print("ex280-htpasswd is already absent", file=sys.stderr)
json.dump({"spec": {"identityProviders": kept}}, sys.stdout)
' > "${patch}"
  oclab patch oauth cluster --type=merge --patch-file "${patch}"
  rm -f "${patch}"
  echo "oauth identity providers:"
  oclab get oauth cluster -o jsonpath='{range .spec.identityProviders[*]}{.name}{" "}{.type}{"\n"}{end}'
  echo
}

require_htpasswd_provider() {
  oclab get oauth cluster -o json | python3 -c '
import json, sys
data = json.load(sys.stdin)
providers = (data.get("spec") or {}).get("identityProviders") or []
if not any(p.get("name") == "ex280-htpasswd" and p.get("type") == "HTPasswd" for p in providers):
    sys.exit("ex280-htpasswd is missing; complete task 01 first")
'
}

restart_oauth() {
  echo "Restarting oauth-openshift so it reloads the HTPasswd secret."
  echo "Console login blips for a minute. The rhbk provider stays in the list."
  oclab -n openshift-authentication rollout restart deployment/oauth-openshift >/dev/null
  oclab -n openshift-authentication rollout status deployment/oauth-openshift --timeout=300s
}

apply_htpasswd_file() {
  local file="$1"
  oclab create secret generic ex280-htpasswd \
    --from-file=htpasswd="${file}" \
    -n openshift-config \
    --dry-run=client -o yaml | oclab apply -f -
}

write_htpasswd() {
  local dest="$1"
  shift
  local first=1
  while [[ $# -gt 0 ]]; do
    local user="$1"
    local pass="$2"
    shift 2
    if [[ "${first}" -eq 1 ]]; then
      htpasswd -c -B -b "${dest}" "${user}" "${pass}"
      first=0
    else
      htpasswd -B -b "${dest}" "${user}" "${pass}"
    fi
  done
}

# Prints "insecure" or "ca". Writes the CA to the path in $1 when the mode is ca.
kube_tls_mode() {
  local ca_path="$1"
  python3 - "${ca_path}" << 'PY'
import json, os, sys, base64, subprocess
ca_path = sys.argv[1]
ctx = os.environ["CLUSTER_CONTEXT"]
raw = subprocess.check_output(
    ["oc", "--context", ctx, "config", "view", "--raw", "-o", "json"],
    text=True,
)
data = json.loads(raw)
contexts = {c["name"]: c["context"] for c in data["contexts"]}
clusters = {c["name"]: c["cluster"] for c in data["clusters"]}
cluster = clusters[contexts[ctx]["cluster"]]
if cluster.get("insecure-skip-tls-verify"):
    print("insecure")
    sys.exit(0)
encoded = cluster.get("certificate-authority-data")
if not encoded:
    sys.exit("kubeconfig has neither a CA nor insecure-skip-tls-verify")
with open(ca_path, "wb") as handle:
    handle.write(base64.b64decode(encoded))
print("ca")
PY
}

# Returns 0 when the user can authenticate. Uses a throwaway kubeconfig.
login_lab_user() {
  local user="$1"
  local pass="$2"
  local kc ca mode rc
  kc="$(mktemp /tmp/ex280-kube.XXXXXX)"
  ca="$(mktemp /tmp/ex280-ca.XXXXXX)"
  mode="$(kube_tls_mode "${ca}")"
  set +e
  if [[ "${mode}" == "insecure" ]]; then
    oc login "${API}" \
      --kubeconfig="${kc}" \
      --insecure-skip-tls-verify=true \
      --username="${user}" \
      --password="${pass}" >/dev/null 2>&1
  else
    oc login "${API}" \
      --kubeconfig="${kc}" \
      --certificate-authority="${ca}" \
      --username="${user}" \
      --password="${pass}" >/dev/null 2>&1
  fi
  rc=$?
  set -e
  rm -f "${kc}" "${ca}"
  return "${rc}"
}

login_lab_user_retry() {
  local user="$1"
  local pass="$2"
  local i
  for i in 1 2 3 4 5 6; do
    if login_lab_user "${user}" "${pass}"; then
      echo "authenticated ${user}"
      return 0
    fi
    echo "waiting for oauth to accept ${user} (${i}/6)"
    sleep 10
  done
  echo "login failed for ${user}" >&2
  return 1
}

ensure_project() {
  local name="$1"
  if oclab get project "${name}" >/dev/null 2>&1; then
    return 0
  fi
  oclab new-project "${name}" --skip-config-write >/dev/null
}

ensure_namespace() {
  local name="$1"
  oclab create namespace "${name}" --dry-run=client -o yaml | oclab apply -f - >/dev/null
}
