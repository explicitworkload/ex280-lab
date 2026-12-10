# 02 — Requests, manual scale, and autoscaling

## Scenario

Give a deployment CPU and memory requests, scale it by hand, then let a horizontal pod autoscaler keep it between a minimum and a maximum.

## Constraints

- Namespace `e414-scale`.
- Deployment `e414-scale`, container name `hello`, image `quay.io/openshift/origin-hello-openshift:latest`, port `8080`, label `app=e414-scale`.
- Requests cpu `50m` and memory `128Mi`. Limits cpu `200m` and memory `256Mi`. Autoscaling on CPU needs a CPU request.
- Scale the deployment to 2 replicas.
- HorizontalPodAutoscaler `e414-scale`: minimum 2, maximum 3, CPU utilization target 60 percent.

The autoscaler will not raise the count above the minimum unless CPU use crosses the target. The minimum is still enforced.

## Done when

- The deployment is available with at least 2 ready replicas, the requests are set, and the autoscaler matches the minimum, maximum, and CPU target.

## Grade

```bash
./exam-4.14/verify/check.sh 02
```

Answer key, after you try: [solutions/02-scale-hpa.md](../solutions/02-scale-hpa.md) and [solutions/02-scale-hpa.sh](../solutions/02-scale-hpa.sh).
