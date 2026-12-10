# 06 — StatefulSet with its own volume

## Scenario

Run one replica of a StatefulSet. The set creates a volume claim for that pod from a template, instead of sharing the claim from task 05.

## Constraints

- Namespace `e414-data`, the same project as task 05.
- Headless Service `e414-db`: `clusterIP: None`, port `8080`, selector `app=e414-db`.
- StatefulSet `e414-db`, service name `e414-db`, one replica, pod label `app=e414-db`.
- Container name `hello`, image `quay.io/openshift/origin-hello-openshift:latest`, port `8080`, task 01 resource sizes.
- `volumeClaimTemplates` entry named `data`: `1Gi`, `ReadWriteOnce`, the cluster's default StorageClass, mounted at `/var/data`.

The claim created for the pod is named `data-e414-db-0`. Deleting the StatefulSet does not delete that claim. Deleting the namespace does.

## Done when

- The StatefulSet has one ready replica and `data-e414-db-0` is `Bound`.

## Grade

```bash
./exam-4.14/verify/check.sh 06
```

Answer key, after you try: [solutions/06-statefulset.md](../solutions/06-statefulset.md) and [solutions/06-statefulset.sh](../solutions/06-statefulset.sh).
