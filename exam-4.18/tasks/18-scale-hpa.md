# 18 — Requests, manual scale, and autoscaling

This was on the EX280 4.14 blueprint, under "reserve and limit application compute capacity" and "scale applications to meet increased demand." It is not a separate 4.18 or 4.22 objective. Project quotas remain, and task 10 already scales a deployment to two replicas. Horizontal pod autoscaling was not named on either later blueprint. The same drill lives in [exam-4.14 task 02](../../exam-4.14/tasks/02-scale-hpa.md).

## Scenario

Give a deployment CPU and memory requests, scale it by hand, then let a horizontal pod autoscaler keep it between a minimum and a maximum.

## Constraints

- Namespace `e418-scale`. This is not project `e418-app`.
- Deployment `e418-scale`, container name `hello`, image `quay.io/openshift/origin-hello-openshift:latest`, port `8080`, label `app=e418-scale`.
- Requests cpu `50m` and memory `128Mi`. Limits cpu `200m` and memory `256Mi`. Autoscaling on CPU needs a CPU request.
- Scale the deployment to 2 replicas.
- HorizontalPodAutoscaler `e418-scale`: minimum 2, maximum 3, CPU utilization target 60 percent.

The autoscaler stays at the minimum unless CPU use crosses the target.

## Done when

- The deployment is available with at least 2 ready replicas, the requests are set, and the autoscaler matches the minimum, maximum, and CPU target.

## Grade

```bash
./exam-4.18/verify/check.sh 18
```

Answer key, after you try: [solutions/18-scale-hpa.md](../solutions/18-scale-hpa.md) and [solutions/18-scale-hpa.sh](../solutions/18-scale-hpa.sh).
