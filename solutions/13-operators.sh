#!/usr/bin/env bash
# Answer key for task 13.
#   ./solutions/13-operators.sh install
#   ./verify/check.sh 13-installed
#   ./solutions/13-operators.sh uninstall
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "${ROOT}/lib/common.sh"

install_operator() {
  require_admin
  oclab apply -f "${ROOT}/solutions/13-operator.yaml"
  echo "waiting for grafana-operator CSV"
  local i phase
  phase=""
  for i in $(seq 1 60); do
    phase="$(oclab get csv -n ex280-operators -o jsonpath='{range .items[*]}{.metadata.name}{" "}{.status.phase}{"\n"}{end}' 2>/dev/null | awk '/^grafana-operator/ {print $2; exit}')"
    if [[ "${phase}" == "Succeeded" ]]; then
      echo "grafana-operator CSV is Succeeded"
      echo "grade now with ./verify/check.sh 13-installed"
      return 0
    fi
    echo "CSV phase=${phase:-pending} (${i}/60)"
    sleep 10
  done
  echo "grafana-operator CSV did not become Succeeded" >&2
  return 1
}

uninstall_operator() {
  require_admin
  if oclab get namespace ex280-operators >/dev/null 2>&1; then
    oclab delete subscription grafana-operator -n ex280-operators --ignore-not-found
    local name
    while read -r name; do
      case "${name}" in
        grafana-operator*) oclab delete csv "${name}" -n ex280-operators --ignore-not-found ;;
      esac
    done < <(oclab get csv -n ex280-operators -o jsonpath='{range .items[*]}{.metadata.name}{"\n"}{end}' 2>/dev/null || true)
    oclab delete operatorgroup ex280-operators -n ex280-operators --ignore-not-found
  fi
  oclab delete namespace ex280-operators --ignore-not-found --wait=true --timeout=180s
  echo "grafana-operator removed; Keycloak, cert-manager, and Lightspeed were not changed"
}

case "${1:-}" in
  install) install_operator ;;
  uninstall) uninstall_operator ;;
  *)
    echo "usage: $0 install|uninstall" >&2
    exit 2
    ;;
esac
