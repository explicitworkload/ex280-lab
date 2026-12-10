#!/usr/bin/env bash
# Removes e418 objects. Leaves every other identity provider and the default self-provisioner group.
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"

if [[ "${E418_CLEANUP:-}" != "yes" ]]; then
  echo "refusing to delete e418 objects; rerun with E418_CLEANUP=yes" >&2
  exit 2
fi

require_admin

if oclab get clusterrolebinding -o json | python3 -c '
import json, sys
data = json.load(sys.stdin)
role, user = sys.argv[1], sys.argv[2]
found = False
for item in data.get("items") or []:
    ref = item.get("roleRef") or {}
    if ref.get("name") != role:
        continue
    if any(subject.get("kind") == "User" and subject.get("name") == user for subject in item.get("subjects") or []):
        found = True
sys.exit(0 if found else 1)
' cluster-admin e418-ops; then
  oclab adm policy remove-cluster-role-from-user cluster-admin e418-ops
fi

if oclab get clusterrolebinding -o json | python3 -c '
import json, sys
data = json.load(sys.stdin)
role, user = sys.argv[1], sys.argv[2]
found = False
for item in data.get("items") or []:
    ref = item.get("roleRef") or {}
    if ref.get("name") != role:
        continue
    if any(subject.get("kind") == "User" and subject.get("name") == user for subject in item.get("subjects") or []):
        found = True
sys.exit(0 if found else 1)
' self-provisioner e418-builder; then
  oclab adm policy remove-cluster-role-from-user self-provisioner e418-builder
fi

oclab adm policy remove-scc-from-user anyuid system:serviceaccount:e418-secure:e418-worker || true
oclab adm policy remove-scc-from-user anyuid -z e418-worker || true

if oclab get clusterrolebinding self-provisioner -o json >/dev/null 2>&1; then
  oclab get clusterrolebinding self-provisioner -o json | python3 -c '
import json, sys
data = json.load(sys.stdin)
auto = ((data.get("metadata") or {}).get("annotations") or {}).get("rbac.authorization.kubernetes.io/autoupdate")
groups = {
    subject.get("name")
    for subject in data.get("subjects") or []
    if subject.get("kind") == "Group"
}
if auto == "false":
    sys.exit("self-provisioner is pinned with autoupdate=false")
if groups and not groups & {"system:authenticated", "system:authenticated:oauth"}:
    sys.exit("self-provisioner groups are not the default authenticated groups")
'
fi

if oclab get namespace e418-operators >/dev/null 2>&1; then
  oclab delete subscription grafana-operator -n e418-operators --ignore-not-found
  csvs="$(oclab get csv -n e418-operators -o jsonpath='{range .items[*]}{.metadata.name}{"\n"}{end}' 2>/dev/null || true)"
  for csv in ${csvs}; do
    case "${csv}" in
      grafana-operator*) oclab delete csv "${csv}" -n e418-operators --ignore-not-found ;;
    esac
  done
  oclab delete operatorgroup e418-operators -n e418-operators --ignore-not-found
fi

oclab delete group e418-developers e418-leads --ignore-not-found
oclab delete user e418-ops e418-builder e418-guest --ignore-not-found
oclab delete identity e418-htpasswd:e418-ops e418-htpasswd:e418-builder e418-htpasswd:e418-guest --ignore-not-found

namespaces="$(oclab get namespace -o jsonpath='{range .items[*]}{.metadata.name}{"\n"}{end}' | grep '^e418-' || true)"
for ns in ${namespaces}; do
  oclab delete namespace "${ns}" --wait=true --timeout=300s
done

had_idp=0
if oclab get oauth cluster -o json | python3 -c '
import json, sys
data = json.load(sys.stdin)
providers = (data.get("spec") or {}).get("identityProviders") or []
sys.exit(0 if any(p.get("name") == "e418-htpasswd" for p in providers) else 1)
'; then
  had_idp=1
fi
if oclab get secret e418-htpasswd -n openshift-config >/dev/null 2>&1; then
  had_idp=1
fi

patch="$(mktemp /tmp/e418-oauth.XXXXXX)"
oclab get oauth cluster -o json | python3 -c '
import json, os, sys
data = json.load(sys.stdin)
keep = os.environ.get("PRESERVE_IDP", "").strip()
providers = (data.get("spec") or {}).get("identityProviders") or []
kept = [p for p in providers if p.get("name") != "e418-htpasswd"]
if keep and any(p.get("name") == keep for p in providers) and not any(p.get("name") == keep for p in kept):
    sys.exit(keep + " was removed from the identity provider list; refusing to patch oauth")
json.dump({"spec": {"identityProviders": kept}}, sys.stdout)
' > "${patch}"
oclab patch oauth cluster --type=merge --patch-file "${patch}"
rm -f "${patch}"
oclab delete secret e418-htpasswd -n openshift-config --ignore-not-found
if [[ "${had_idp}" -eq 1 ]]; then
  restart_oauth
fi

current="$(oclab get project.config.openshift.io cluster -o jsonpath='{.spec.projectRequestTemplate.name}' 2>/dev/null || true)"
if [[ "${current}" == "e418-project-request" ]]; then
  state="${LAB}/exam-4.18/.previous-template"
  previous=""
  if [[ -f "${state}" ]]; then
    previous="$(cat "${state}")"
  fi
  if [[ -n "${previous}" ]]; then
    oclab patch project.config.openshift.io cluster --type=merge \
      -p "{\"spec\":{\"projectRequestTemplate\":{\"name\":\"${previous}\"}}}"
  else
    oclab patch project.config.openshift.io cluster --type=json \
      -p '[{"op":"remove","path":"/spec/projectRequestTemplate"}]'
  fi
  rm -f "${state}"
fi
oclab delete template e418-project-request -n openshift-config --ignore-not-found
echo "e418 objects removed"
