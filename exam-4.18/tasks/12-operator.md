# 12 — Install an operator

## Scenario

Install grafana-operator into its own namespace so the install does not take over the cluster. The parent lab installs the File Integrity Operator in `openshift-file-integrity`, which is a different package.

## Constraints

- Namespace `e418-operators`.
- OperatorGroup `e418-operators` with `targetNamespaces` containing only `e418-operators`.
- Subscription `grafana-operator`, channel `v5`, source `community-operators`, source namespace `openshift-marketplace`, install plan approval `Automatic`.
- Do not delete CustomResourceDefinitions when you remove it. Task 25 deletes the subscription before the CSV.

If a grafana-operator subscription already exists in another namespace, a second install of the same package can be rejected by OLM. Remove the other subscription first, or grade this task only on a cluster that does not already have that package.

## Done when

- The operator group and the subscription exist. After the CSV is `Succeeded`, grade `12-installed`. `./exam-4.18/verify/check.sh` does not wait for that CSV.

## Grade

```bash
./exam-4.18/verify/check.sh 12
./exam-4.18/verify/check.sh 12-installed
```

Answer key, after you try: [solutions/12-operator.md](../solutions/12-operator.md) and [solutions/12-operator.sh](../solutions/12-operator.sh).
