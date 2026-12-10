# 09 — Remove the 4.14 drills

Walkthrough for [09-cleanup.sh](09-cleanup.sh).

The script deletes six namespaces and waits. Claims, image streams, autoscalers, and the StatefulSet volume go with the namespaces. `gp3-csi` uses reclaim policy `Delete`, so the EBS volumes are removed with the claims. Storage classes, `oauth/cluster`, the parent `ex280` projects, and node taints are left alone.

The script exits 2 unless you set the variable:

```bash
E414_CLEANUP=yes ./exam-4.14/solutions/09-cleanup.sh
./exam-4.14/verify/check.sh 09
```

`oc delete namespace --wait` can take several minutes while the volumes detach.
