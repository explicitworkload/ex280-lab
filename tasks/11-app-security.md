# 11 — Service account, SCC, and API access

## Scenario

Run a worker that can read pods in its own project, run as uid 1000, and see a mounted token. It cannot delete pods or read secrets through the API, and the shop users do not receive `anyuid`.

## Constraints

- Namespace `ex280-secure`.
- Service account `ex280-worker`.
- Role `ex280-pod-reader` allows only `get` and `list` on core `pods`. RoleBinding attaches that role to the service account in this namespace.
- Secret `ex280-app-secret`, key `TOKEN`, value `ex280-lab-token`.
- Deployment `ex280-worker` uses the service account, `runAsUser: 1000`, image `quay.io/openshift/origin-hello-openshift:latest`, task 04 resource sizes, and mounts the secret at `/var/run/ex280`. The pod automounts its service account token.
- Grant SCC `anyuid` to that service account only. `ex280-deva`, `ex280-devb`, and `ex280-lead` cannot use `anyuid`.

## Done when

- The deployment is available and the pod is uid 1000 with the secret mounted.
- As `system:serviceaccount:ex280-secure:ex280-worker`: `get pods` is allowed, `delete pods` is denied, and `get secrets` is denied.
- That service account can use `securitycontextconstraints/anyuid`.

## Grade

```bash
./verify/check.sh 11
```

Answer key, after you try: [solutions/11-app-security.md](../solutions/11-app-security.md) and [solutions/11-app-security.sh](../solutions/11-app-security.sh).
