# 18 — Requests, manual scale, and autoscaling

This was on the EX280 4.14 blueprint. Horizontal pod autoscaling is not named on the 4.18 or 4.22 lists. Walkthrough for [18-scale-hpa.sh](18-scale-hpa.sh) and [18-scale.yaml](18-scale.yaml).

CPU autoscaling needs a CPU request. The memory request is set in the same command. The autoscaler stays at the minimum until CPU use crosses 60 percent, so two replicas is the expected steady state.

```bash
oc apply -f exam-4.18/solutions/18-scale.yaml
oc -n e418-scale set resources deployment/e418-scale \
  --requests=cpu=50m,memory=128Mi \
  --limits=cpu=200m,memory=256Mi
oc -n e418-scale scale deployment/e418-scale --replicas=2
oc -n e418-scale autoscale deployment/e418-scale --min=2 --max=3 --cpu-percent=60
```

## Check

```bash
./exam-4.18/verify/check.sh 18
```
