# 06 — Kustomize overlay

## Scenario

Keep the hello app in a base and an overlay. The overlay is what you apply.

## Constraints

- Base contains the task 04 service and edge route and the task 05 config map, secret, env vars, and volume mounts. Base replica count is 1.
- Overlay sets replicas to 2 and adds env `OVERLAY=edge` on container `hello`.
- Apply the overlay with `oc apply -k`.
- The config map and secret names stay `ex280-hello-config` and `ex280-hello-secret`.

## Done when

- `ex280-hello` is available with 2 replicas, env `OVERLAY=edge`, and the task 05 env vars and mounts still present.
- `./verify/check.sh 04` and `./verify/check.sh 05` still pass.

## Grade

```bash
./verify/check.sh 06
```

Answer key, after you try: [solutions/06-kustomize.md](../solutions/06-kustomize.md) and [solutions/06-kustomize.sh](../solutions/06-kustomize.sh).
