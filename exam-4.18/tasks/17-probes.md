# 17 — Health probes

This was on the EX280 4.14 blueprint, under "configure applications for reliability." It is not on the 4.18 or 4.22 objective lists. The same drill lives in [exam-4.14 task 01](../../exam-4.14/tasks/01-probes.md). Names here use the `e418` prefix so this set cleans up with task 25.

## Scenario

Add liveness and readiness probes to a small HTTP deployment so a stuck process is restarted and traffic waits until the process is serving.

## Constraints

- Namespace `e418-probes`.
- Deployment `e418-probe`, container name `hello`.
- Image `quay.io/openshift/origin-hello-openshift:latest`, container port `8080`.
- Pod label and selector `app=e418-probe`. One replica.
- Requests cpu `50m` and memory `64Mi`. Limits cpu `200m` and memory `256Mi`.
- Liveness probe: HTTP GET `/` on port `8080`, `initialDelaySeconds` 5, `timeoutSeconds` 2, `periodSeconds` 10, `failureThreshold` 3.
- Readiness probe: HTTP GET `/` on port `8080`, `initialDelaySeconds` 2, `timeoutSeconds` 1, `periodSeconds` 5, `failureThreshold` 3.

This image listens on 8080. A probe aimed at a closed port restarts the container.

## Done when

- The deployment is available and both probes are set as above.

## Grade

```bash
./exam-4.18/verify/check.sh 17
```

Answer key, after you try: [solutions/17-probes.md](../solutions/17-probes.md) and [solutions/17-probes.sh](../solutions/17-probes.sh).
