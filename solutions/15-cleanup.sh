#!/usr/bin/env bash
# Remove ex280 lab objects from the context in cluster.env. Leaves every other identity provider.
# Usage: EX280_CLEANUP=yes ./solutions/15-cleanup.sh
set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/lib/common.sh"

if [[ "${EX280_CLEANUP:-}" != "yes" ]]; then
  echo "Set EX280_CLEANUP=yes to remove ex280 lab objects from ${CLUSTER_CONTEXT}." >&2
  exit 2
fi

require_admin
echo "Cleaning lab objects on ${CLUSTER_CONTEXT}"

provider_present=0
if oclab get oauth cluster -o jsonpath='{range .spec.identityProviders[*]}{.name}{"\n"}{end}' | grep -qx 'ex280-htpasswd'; then
  provider_present=1
fi
secret_present=0
if oclab get secret ex280-htpasswd -n openshift-config >/dev/null 2>&1; then
  secret_present=1
fi

if oclab get namespace openshift-file-integrity >/dev/null 2>&1; then
  oclab delete subscription file-integrity-operator -n openshift-file-integrity --ignore-not-found
  while read -r name; do
    case "${name}" in
      file-integrity-operator*) oclab delete csv "${name}" -n openshift-file-integrity --ignore-not-found ;;
    esac
  done < <(oclab get csv -n openshift-file-integrity -o jsonpath='{range .items[*]}{.metadata.name}{"\n"}{end}' 2>/dev/null || true)
  oclab delete operatorgroup file-integrity-operator -n openshift-file-integrity --ignore-not-found
  oclab delete namespace openshift-file-integrity --ignore-not-found --wait=true --timeout=180s
fi

if command -v helm >/dev/null 2>&1 && oclab get namespace ex280-helm >/dev/null 2>&1; then
  helm uninstall ex280-web --kube-context "${CLUSTER_CONTEXT}" -n ex280-helm --ignore-not-found >/dev/null 2>&1 || true
fi

delete_prefixed() {
  local kind="$1"
  local prefix="$2"
  local name
  while read -r name; do
    case "${name}" in
      "${prefix}"*)
        echo "delete ${kind}/${name}"
        oclab delete "${kind}" "${name}" --ignore-not-found --wait=true --timeout=300s
        ;;
    esac
  done < <(oclab get "${kind}" -o jsonpath='{range .items[*]}{.metadata.name}{"\n"}{end}' 2>/dev/null || true)
}

delete_prefixed namespace ex280-
delete_prefixed clusterresourcequota ex280-
delete_prefixed clusterrolebinding ex280-
delete_prefixed clusterrole ex280-
delete_prefixed group ex280-
delete_prefixed identity ex280-
delete_prefixed user ex280-

current_template="$(oclab get project.config.openshift.io cluster -o jsonpath='{.spec.projectRequestTemplate.name}' 2>/dev/null || true)"
if [[ "${current_template}" == "ex280-project-request" ]]; then
  echo "clear project request template ex280-project-request"
  oclab patch project.config.openshift.io cluster --type=json \
    -p '[{"op":"remove","path":"/spec/projectRequestTemplate"}]'
fi
oclab delete template ex280-project-request -n openshift-config --ignore-not-found

python3 - << 'PY'
import json, os, subprocess
ctx = os.environ["CLUSTER_CONTEXT"]
raw = subprocess.check_output(["oc", "--context", ctx, "get", "clusterrolebinding", "-o", "json"], text=True)
for item in json.loads(raw).get("items") or []:
    subjects = item.get("subjects") or []
    kept = []
    removed = False
    for subject in subjects:
        name = subject.get("name") or ""
        namespace = subject.get("namespace") or ""
        if name.startswith("ex280-") or name.startswith("system:serviceaccount:ex280-") or namespace.startswith("ex280-"):
            removed = True
            continue
        kept.append(subject)
    if not removed:
        continue
    binding = item["metadata"]["name"]
    print(f"drop ex280 subjects from clusterrolebinding/{binding}")
    patch = json.dumps({"subjects": kept})
    subprocess.check_call(["oc", "--context", ctx, "patch", "clusterrolebinding", binding, "--type=merge", "-p", patch])
PY

oclab delete secret ex280-htpasswd -n openshift-config --ignore-not-found
remove_htpasswd_provider
if [[ "${provider_present}" -eq 1 || "${secret_present}" -eq 1 ]]; then
  restart_oauth
fi

echo "oauth identity providers now:"
oclab get oauth cluster -o jsonpath='{range .spec.identityProviders[*]}{.name}{" "}{.type}{"\n"}{end}'
echo
echo "cleanup finished"
