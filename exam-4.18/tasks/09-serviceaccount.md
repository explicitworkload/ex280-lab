# 09 — Service account and SCC

## Scenario

Run a worker as a service account that can read pods, cannot delete them, and may use SCC `anyuid` so the container can run as uid 1000.

## Constraints

- Namespace `e418-secure`.
- Service account `e418-worker`.
- Role `e418-pod-reader` allows only `get` and `list` on pods. RoleBinding grants it to that service account.
- `anyuid` is granted to the service account, not to the three human users.
- Deployment `e418-worker`, container name `worker`, image `registry.access.redhat.com/ubi9/ubi:latest`, command `/bin/sleep infinity`, `serviceAccountName` `e418-worker`, `runAsUser` `1000`, the same resource sizes as task 08.

## Done when

- The deployment is available and running as uid 1000.
- The service account can get pods, cannot delete pods, and can use `anyuid`.

## Grade

```bash
./exam-4.18/verify/check.sh 09
```

Answer key, after you try: [solutions/09-serviceaccount.md](../solutions/09-serviceaccount.md) and [solutions/09-serviceaccount.sh](../solutions/09-serviceaccount.sh).
