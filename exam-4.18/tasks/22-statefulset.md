# 22 — StatefulSet with its own volume

This was on the EX280 4.14 blueprint as "manage non-shared storage with stateful sets." It is not on the 4.18 or 4.22 lists. The same drill lives in [exam-4.14 task 06](../../exam-4.14/tasks/06-statefulset.md).

## Scenario

Run one replica of a StatefulSet. The set creates a volume claim for that pod from a template, instead of sharing the claim from task 21.

## Constraints

- Namespace `e418-data`, the same project as task 21.
- Headless Service `e418-db`: `clusterIP: None`, port `8080`, selector `app=e418-db`.
- StatefulSet `e418-db`, service name `e418-db`, one replica, pod label `app=e418-db`.
- Container name `hello`, image `quay.io/openshift/origin-hello-openshift:latest`, port `8080`, task 17 resource sizes.
- `volumeClaimTemplates` entry named `data`: `1Gi`, `ReadWriteOnce`, the cluster's default StorageClass, mounted at `/var/data`.

The claim for the pod is `data-e418-db-0`. Deleting the StatefulSet does not delete that claim. Deleting the namespace does.

## Done when

- The StatefulSet has one ready replica and `data-e418-db-0` is `Bound`.

## Grade

```bash
./exam-4.18/verify/check.sh 22
```

Answer key, after you try: [solutions/22-statefulset.md](../solutions/22-statefulset.md) and [solutions/22-statefulset.sh](../solutions/22-statefulset.sh).
