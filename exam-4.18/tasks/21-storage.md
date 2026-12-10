# 21 — Persistent claim on the default storage class

This was on the EX280 4.14 blueprint as "provision persistent storage volumes" and "use storage classes." It is not on the 4.18 or 4.22 lists. The same drill lives in [exam-4.14 task 05](../../exam-4.14/tasks/05-storage.md).

## Scenario

Request block storage from the cluster's default storage class and mount it on a deployment.

## Constraints

- Namespace `e418-data`.
- PersistentVolumeClaim `e418-web`: `1Gi`, access mode `ReadWriteOnce`, using the cluster's default StorageClass. On this sandbox that class is `gp3-csi`. Another cluster uses whatever class is marked default.
- Deployment `e418-web`, container name `hello`, image `quay.io/openshift/origin-hello-openshift:latest`, port `8080`, label `app=e418-web`, one replica, task 17 resource sizes.
- Mount the claim at `/data`.

`gp3-csi` is the default class on this sandbox. It is EBS, so the mode is `ReadWriteOnce`, and the claim stays Pending until a pod is scheduled. The class cannot do `ReadOnlyMany`.

## Done when

- The claim is `Bound` and the available deployment mounts it at `/data`.

## Grade

```bash
./exam-4.18/verify/check.sh 21
```

Answer key, after you try: [solutions/21-storage.md](../solutions/21-storage.md) and [solutions/21-storage.sh](../solutions/21-storage.sh).
