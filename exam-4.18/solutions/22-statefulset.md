# 22 — StatefulSet with its own volume

This was on the EX280 4.14 blueprint. StatefulSets are not on the 4.18 or 4.22 lists. Walkthrough for [22-statefulset.sh](22-statefulset.sh) and [22-statefulset.yaml](22-statefulset.yaml).

The headless service has `clusterIP: None` and the same selector as the set. `volumeClaimTemplates` creates `data-e418-db-0` for the first pod and mounts it at `/var/data`. That claim is not the `e418-web` claim from task 21.

```bash
oc apply -f exam-4.18/solutions/22-statefulset.yaml
oc -n e418-data rollout status statefulset/e418-db
oc -n e418-data get pvc data-e418-db-0
```

## Check

```bash
./exam-4.18/verify/check.sh 22
```
