# 02 — Requests, manual scale, and autoscaling

Walkthrough for [02-scale-hpa.sh](02-scale-hpa.sh) and [02-scale.yaml](02-scale.yaml).

The manifest starts at one replica and smaller memory so the next commands are what change the live object.

CPU autoscaling compares current CPU with the container's CPU request. Without a CPU request, the autoscaler has no baseline and will not act on CPU.

```bash
oc -n e414-scale set resources deployment/e414-scale \
  --requests=cpu=50m,memory=128Mi \
  --limits=cpu=200m,memory=256Mi
oc -n e414-scale scale deployment/e414-scale --replicas=2
oc -n e414-scale autoscale deployment/e414-scale --min=2 --max=3 --cpu-percent=60
oc -n e414-scale rollout status deployment/e414-scale
oc -n e414-scale get hpa e414-scale
```

`oc scale` sets `spec.replicas` now. `oc autoscale` creates a HorizontalPodAutoscaler. The minimum is 2, so the scaler keeps at least the replica count you just set. It will not go past 3. It adds a replica only when CPU use stays above 60 percent of the request. An idle hello process stays at 2, and that still meets the task.

`oc autoscale` fails if `hpa/e414-scale` already exists. The script skips the create in that case. To change an existing autoscaler, edit the object or delete it and create it again.

## Check

```bash
./exam-4.14/verify/check.sh 02
```
