# 21 — Persistent claim on the default storage class

This was on the EX280 4.14 blueprint. Persistent storage is not on the 4.18 or 4.22 lists. Walkthrough for [21-storage.sh](21-storage.sh) and [21-storage.yaml](21-storage.yaml).

The manifest leaves `storageClassName` empty so the cluster's default class is used. On this sandbox that class is `gp3-csi`, which is EBS and waits for a pod before it binds. The grade checks Bound, `1Gi`, and `ReadWriteOnce`. Do not request `ReadOnlyMany` or `ReadWriteMany` from a block class.

```bash
oc apply -f exam-4.18/solutions/21-storage.yaml
oc -n e418-data rollout status deployment/e418-web
oc -n e418-data get pvc e418-web
```

## Check

```bash
./exam-4.18/verify/check.sh 21
```
