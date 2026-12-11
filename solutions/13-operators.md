# 13 — File Integrity Operator and cluster monitoring

Walkthrough for [13-operators.sh](13-operators.sh) and [13-operator.yaml](13-operator.yaml).

The File Integrity Operator is installed from `redhat-operators` into `openshift-file-integrity`. The namespace label `openshift.io/cluster-monitoring=true` is what opts that namespace into the cluster monitoring stack. Without it, the operator's metrics are not scraped by cluster monitoring.

On 4.22 the namespace also needs `pod-security.kubernetes.io/enforce=privileged`. The operator's daemon set is privileged.

This task does not ask you to remove the operator. [15-cleanup.sh](15-cleanup.sh) deletes this install, including the namespace, and leaves other operators alone. It also leaves the operator CRDs in place.

## Install

```bash
./solutions/13-operators.sh install
```

The manifest creates:

- Namespace `openshift-file-integrity` with the two labels.
- `OperatorGroup/file-integrity-operator` targeting that namespace.
- `Subscription/file-integrity-operator` with channel `stable`, package `file-integrity-operator`, source `redhat-operators`, and `installPlanApproval: Automatic`.

Wait until a CSV whose name starts with `file-integrity-operator` shows phase `Succeeded`.

## Check

```bash
oc get csv -n openshift-file-integrity
oc get namespace openshift-file-integrity --show-labels
./verify/check.sh 13
```
