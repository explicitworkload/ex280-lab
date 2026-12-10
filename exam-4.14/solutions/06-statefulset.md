# 06 — StatefulSet with its own volume

Walkthrough for [06-statefulset.sh](06-statefulset.sh) and [06-statefulset.yaml](06-statefulset.yaml).

A StatefulSet gives each replica a stable name and, through `volumeClaimTemplates`, its own claim. Replica 0 is pod `e414-db-0`. The template named `data` creates claim `data-e414-db-0`. That claim is not the `e414-web` claim from task 05.

`serviceName: e414-db` must match a Service. `clusterIP: None` makes it headless, so the pod DNS name is stable. This task does not need clients to use that DNS. The service still has to exist or the set will not become ready.

```bash
oc apply -f exam-4.14/solutions/06-statefulset.yaml
oc -n e414-data rollout status statefulset/e414-db
oc -n e414-data get pvc data-e414-db-0
```

Deleting the StatefulSet leaves `data-e414-db-0` in the namespace. Deleting namespace `e414-data` deletes both claims. Task 09 does that. Do not delete the StorageClass.

One replica is enough on this exercise. A second replica would create `data-e414-db-1` and another EBS volume.

## Check

```bash
./exam-4.14/verify/check.sh 06
```
