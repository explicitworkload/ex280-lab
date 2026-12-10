# 01 — Health probes

## Scenario

Add liveness and readiness probes to a small HTTP deployment so a stuck process is restarted and traffic waits until the process is serving.

## Constraints

- Namespace `e414-probes`.
- Deployment `e414-probe`, container name `hello`.
- Image `quay.io/openshift/origin-hello-openshift:latest`, container port `8080`.
- Pod label and selector `app=e414-probe`. One replica.
- Requests cpu `50m` and memory `64Mi`. Limits cpu `200m` and memory `256Mi`.
- Liveness probe: HTTP GET `/` on port `8080`, `initialDelaySeconds` 5, `timeoutSeconds` 2, `periodSeconds` 10, `failureThreshold` 3.
- Readiness probe: HTTP GET `/` on port `8080`, `initialDelaySeconds` 2, `timeoutSeconds` 1, `periodSeconds` 5, `failureThreshold` 3.

This image listens on 8080. A probe aimed at a port the process does not open will restart the container.

## Done when

- The deployment is available and both probes are set as above.

## Grade

```bash
./exam-4.14/verify/check.sh 01
```

Answer key, after you try: [solutions/01-probes.md](../solutions/01-probes.md) and [solutions/01-probes.sh](../solutions/01-probes.sh).
