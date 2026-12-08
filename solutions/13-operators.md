# 13 — Install an operator, then remove it

Walkthrough for [13-operators.sh](13-operators.sh) and [13-operator.yaml](13-operator.yaml).

Operator Lifecycle Manager installs an operator from a `Subscription`. This catalog entry, `grafana-operator` on channel `v5` from `community-operators`, supports `OwnNamespace`, so it can be installed into one namespace and removed afterward. Keycloak, cert-manager, and Lightspeed are already installed and are left alone.

## 1. Namespace, operator group, and subscription

```bash
./solutions/13-operators.sh install
```

The manifest creates three objects:

- `Namespace/ex280-operators`. A Namespace object skips the task 03 project quota, which is too small for an operator install.
- `OperatorGroup/ex280-operators` with `targetNamespaces: [ex280-operators]`. The operator group tells OLM which namespaces this installation watches. Listing the operator's own namespace selects the `OwnNamespace` install mode.
- `Subscription/grafana-operator` with `channel: v5`, `name: grafana-operator`, `source: community-operators`, `sourceNamespace: openshift-marketplace`, and `installPlanApproval: Automatic`.

Automatic approval creates an InstallPlan and then a ClusterServiceVersion. The script polls for up to 10 minutes:

```bash
oc get csv -n ex280-operators
```

Wait until a CSV whose name starts with `grafana-operator` shows phase `Succeeded`.

## 2. Grade the installed state before you remove it

```bash
./verify/check.sh 13-installed
```

The full `./verify/check.sh` run expects the operator to be gone, so grade the midpoint while the CSV is still `Succeeded`.

## 3. Remove it in order

```bash
./solutions/13-operators.sh uninstall
```

Order matters:

1. Delete the `Subscription`. If you delete the CSV first, the Subscription creates it again.
2. Delete the `grafana-operator` CSV in that namespace.
3. Delete the `OperatorGroup`.
4. Delete the namespace and wait until it is gone.

CRDs are left in place. Removing CRDs is out of scope, and the Loki CRDs named `*.loki.grafana.com` belong to the cluster logging stack, not to this operator.

## Check

```bash
./verify/check.sh 13
```
