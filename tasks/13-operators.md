# 13 — Install an operator, then remove it

## Scenario

Install a small optional operator into its own namespace, confirm the CSV, then remove it. Operators that were already installed stay installed.

## Constraints

- Namespace `ex280-operators`, created as a namespace (this avoids the task 03 project quota).
- `OperatorGroup` `ex280-operators` targets that namespace.
- `Subscription` `grafana-operator`:
  - channel `v5`
  - package `grafana-operator`
  - source `community-operators`
  - source namespace `openshift-marketplace`
  - install plan approval `Automatic`
- This catalog entry supports `OwnNamespace` on this cluster.
- Wait until a `grafana-operator` CSV in that namespace is `Succeeded`. Grade that midpoint with `./verify/check.sh 13-installed`.
- Then delete the subscription, the CSV, the operator group, and the namespace.
- Leave the operator's CRDs in place. Deleting CRDs is out of scope and can hit the wrong objects.

## Done when

- The midpoint check passes while the CSV is `Succeeded`.
- After removal, namespace `ex280-operators` is gone and no subscription named `grafana-operator` remains.
- Operators that were already on the cluster are still installed. The grader does not require cert-manager or OpenShift Lightspeed.

## Grade

```bash
./verify/check.sh 13-installed
./verify/check.sh 13
```

Answer key, after you try: [solutions/13-operators.md](../solutions/13-operators.md) and [solutions/13-operators.sh](../solutions/13-operators.sh).
