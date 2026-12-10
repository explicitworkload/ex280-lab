# 05 — Persistent claim on the default storage class

## Scenario

Request block storage from the cluster's default storage class and mount it on a deployment.

## Constraints

- Namespace `e414-data`.
- PersistentVolumeClaim `e414-web`: `1Gi`, access mode `ReadWriteOnce`, using the cluster's default StorageClass. On this sandbox that class is `gp3-csi`. Another cluster uses whatever class is marked default.
- Deployment `e414-web`, container name `hello`, image `quay.io/openshift/origin-hello-openshift:latest`, port `8080`, label `app=e414-web`, one replica, task 01 resource sizes.
- Mount the claim at `/data`.

`gp3-csi` is the default class on this sandbox. It is EBS, so the access mode is `ReadWriteOnce`, and the volume stays Pending until a pod is scheduled (`WaitForFirstConsumer`). The reclaim policy on that class is `Delete`. A manual `PersistentVolume` with `ReadOnlyMany` and `Retain` needs a volume the cluster can actually attach. This class cannot do `ReadOnlyMany`. The file class `ocs-storagecluster-cephfs` can, but this task does not use it.

## Done when

- The claim is `Bound` and the available deployment mounts it at `/data`.

## Grade

```bash
./exam-4.14/verify/check.sh 05
```

Answer key, after you try: [solutions/05-storage.md](../solutions/05-storage.md) and [solutions/05-storage.sh](../solutions/05-storage.sh).
