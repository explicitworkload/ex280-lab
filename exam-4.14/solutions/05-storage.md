# 05 — Persistent claim on the default storage class

Walkthrough for [05-storage.sh](05-storage.sh) and [05-storage.yaml](05-storage.yaml).

A PersistentVolumeClaim asks for size and access. The storage class decides which provisioner creates the volume. On this sandbox the default class is `gp3-csi` (`ebs.csi.aws.com`). EBS is block storage: one node mounts it, so the access mode is `ReadWriteOnce`. The class uses `WaitForFirstConsumer`, so the claim stays `Pending` until the deployment pod is scheduled. Apply the claim and the deployment together, then wait for the rollout. The rollout is what makes the claim bind.

```bash
oc get sc
oc apply -f exam-4.14/solutions/05-storage.yaml
oc -n e414-data rollout status deployment/e414-web
oc -n e414-data get pvc e414-web
```

`gp3-csi` reclaim policy is `Delete`. When the claim is deleted, the volume is deleted. A manual PersistentVolume with `persistentVolumeReclaimPolicy: Retain` keeps the disk after the claim is gone. That object also needs a real volume handle. An empty hostPath or a `ReadOnlyMany` mode will not bind to this EBS class. `ReadWriteMany` on this cluster belongs to the file class `ocs-storagecluster-cephfs`, which this task does not use.

The hello image does not read `/data`. The mount is there so the volume is actually in use. A claim that nothing mounts can sit `Pending` forever under `WaitForFirstConsumer`.

## Check

```bash
./exam-4.14/verify/check.sh 05
```
