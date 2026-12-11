# 13 — File Integrity Operator and cluster monitoring

## Scenario

Install the File Integrity Operator and turn on cluster monitoring for its namespace. Leave it installed. Operators that were already on the cluster stay installed.

## Constraints

- Namespace `openshift-file-integrity`. This operator installs into that namespace.
- Label `openshift.io/cluster-monitoring=true` on that namespace. Cluster monitoring scrapes the operator's metrics only when this label is present.
- On OpenShift 4.22, also label `pod-security.kubernetes.io/enforce=privileged`. The operator runs a privileged daemon set, and the namespace rejects those pods without that label.
- `OperatorGroup` `file-integrity-operator` targets `openshift-file-integrity`.
- `Subscription` `file-integrity-operator`:
  - channel `stable`
  - package `file-integrity-operator`
  - source `redhat-operators`
  - source namespace `openshift-marketplace`
  - install plan approval `Automatic`
- Wait until a `file-integrity-operator` CSV in that namespace is `Succeeded`.
- Do not uninstall it for this task. Task 15 removes the lab's copy.

The install steps are in the 4.22 security guide, [File Integrity Operator](https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/security_and_compliance/file-integrity-operator). The namespace example on that page is where the cluster-monitoring label is set.

## Done when

- The namespace has both labels, the subscription matches the constraints, and the CSV is `Succeeded`.

## Grade

```bash
./verify/check.sh 13
```

Answer key, after you try: [solutions/13-operators.md](../solutions/13-operators.md) and [solutions/13-operators.sh](../solutions/13-operators.sh).
