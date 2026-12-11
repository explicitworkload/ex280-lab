#!/usr/bin/env bash
# Answer key for task 13.
#   ./solutions/13-operators.sh install
#   ./solutions/13-operators.sh uninstall
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "${ROOT}/lib/common.sh"

NS=openshift-file-integrity

install_operator() {
  require_admin
  oclab apply -f "${ROOT}/solutions/13-operator.yaml"
  echo "waiting for file-integrity-operator CSV"
  local i phase
  phase=""
  for i in $(seq 1 60); do
    phase="$(oclab get csv -n "${NS}" -o jsonpath='{range .items[*]}{.metadata.name}{" "}{.status.phase}{"\n"}{end}' 2>/dev/null | awk '/^file-integrity-operator/ {print $2; exit}')"
    if [[ "${phase}" == "Succeeded" ]]; then
      echo "file-integrity-operator CSV is Succeeded"
      echo "grade now with ./verify/check.sh 13"
      return 0
    fi
    echo "CSV phase=${phase:-pending} (${i}/60)"
    sleep 10
  done
  echo "file-integrity-operator CSV did not become Succeeded" >&2
  return 1
}

uninstall_operator() {
  require_admin
  if oclab get namespace "${NS}" >/dev/null 2>&1; then
    oclab delete subscription file-integrity-operator -n "${NS}" --ignore-not-found
    local name
    while read -r name; do
      case "${name}" in
        file-integrity-operator*) oclab delete csv "${name}" -n "${NS}" --ignore-not-found ;;
      esac
    done < <(oclab get csv -n "${NS}" -o jsonpath='{range .items[*]}{.metadata.name}{"\n"}{end}' 2>/dev/null || true)
    oclab delete operatorgroup file-integrity-operator -n "${NS}" --ignore-not-found
  fi
  oclab delete namespace "${NS}" --ignore-not-found --wait=true --timeout=180s
  echo "file-integrity-operator removed; operators that were already installed were not changed"
}

case "${1:-}" in
  install) install_operator ;;
  uninstall) uninstall_operator ;;
  *)
    echo "usage: $0 install|uninstall" >&2
    exit 2
    ;;
esac
