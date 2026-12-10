#!/usr/bin/env bash
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"
require_admin

ensure_user() {
  oclab create user "$1" --dry-run=client -o yaml | oclab apply -f -
}

ensure_user e418-ops
ensure_user e418-builder
ensure_user e418-guest
oclab adm policy add-cluster-role-to-user cluster-admin e418-ops
oclab adm policy add-cluster-role-to-user self-provisioner e418-builder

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
    sys.exit("self-provisioner is pinned with autoupdate=false; refusing to continue")
if groups and not groups & {"system:authenticated", "system:authenticated:oauth"}:
    sys.exit("self-provisioner groups are not the default authenticated groups")
'
echo "task 03 applied"
