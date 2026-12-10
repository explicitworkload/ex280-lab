# 23 — Placement and a toleration

Taints and placement were not on the published 4.14, 4.18, or 4.22 objective lists. They are in the 4.14 course notes and in exam-4.14 task 07, so this task is here to keep that drill. Walkthrough for [23-scheduling.sh](23-scheduling.sh) and [23-place.yaml](23-place.yaml).

Required node affinity keeps the pod on a node labeled `node-role.kubernetes.io/worker`. A compact cluster's control-plane nodes also have that label, and the grade accepts them. The toleration matches a taint this lab never adds. Do not run `oc adm taint`.

```bash
oc apply -f exam-4.18/solutions/23-place.yaml
oc -n e418-place rollout status deployment/e418-place
```

## Check

```bash
./exam-4.18/verify/check.sh 23
```
