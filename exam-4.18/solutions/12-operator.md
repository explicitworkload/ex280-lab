# 12 — Install an operator

Walkthrough for [12-operator.sh](12-operator.sh) and [12-operator.yaml](12-operator.yaml).

`targetNamespaces: [e418-operators]` installs the operator into that namespace only. Channel `v5` and source `community-operators` match the current community grafana operator. Approval `Automatic` lets OLM create the InstallPlan without a manual approve.

```bash
oc apply -f exam-4.18/solutions/12-operator.yaml
oc get subscription,csv,operatorgroup -n e418-operators
```

Wait until the CSV phase is `Succeeded`, then:

```bash
./exam-4.18/verify/check.sh 12-installed
```

Delete the subscription before the CSV when you remove it. Task 25 does that and does not delete CustomResourceDefinitions. A second grafana-operator subscription on a cluster that already has one can be rejected. Use one install at a time. The parent lab's operator is file-integrity-operator, not this package.

## Check

```bash
./exam-4.18/verify/check.sh 12
```
