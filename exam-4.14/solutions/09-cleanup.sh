#!/usr/bin/env bash
# Removes e414 namespaces only. Does not change oauth, storage classes, or node taints.
set -euo pipefail
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "${LAB}/lib/common.sh"

if [[ "${E414_CLEANUP:-}" != "yes" ]]; then
  echo "refusing to delete e414 objects; rerun with E414_CLEANUP=yes" >&2
  exit 2
fi

require_admin
for ns in e414-probes e414-scale e414-release e414-images e414-data e414-place; do
  oclab delete namespace "${ns}" --ignore-not-found --wait=true --timeout=300s
done
echo "e414 namespaces removed"
