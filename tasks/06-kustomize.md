# 06 — Kustomize overlay

## Scenario

Write a Kustomize base and overlay for the hello app already running in `ex280-shop`. You create both directories, then apply the overlay. The tree under `solutions/06-kustomize/` is the answer key, listed at the bottom, after you try.

## Constraints

- The base describes the app from tasks 04 and 05: the deployment, the service, the edge route, the config map, the secret, the environment variables, and the volume mounts. Base replica count is 1. The container name stays `hello`.
- The overlay points at that base. It sets replicas to 2 and adds env `OVERLAY=edge` on container `hello`.
- Apply that overlay directory with `oc apply -k`. That command builds the overlay and applies the result.
- The config map and secret names stay `ex280-hello-config` and `ex280-hello-secret`. The task 05 environment variables and mounts stay on the container.
- Directory names are yours. The grader reads the live deployment, not your files.

## Done when

- `ex280-hello` is available with 2 replicas, env `OVERLAY=edge`, and the task 05 env vars and mounts still present.
- `./verify/check.sh 04` and `./verify/check.sh 05` still pass.

## Grade

```bash
./verify/check.sh 06
```

Answer key, after you try: [solutions/06-kustomize.md](../solutions/06-kustomize.md) and [solutions/06-kustomize.sh](../solutions/06-kustomize.sh).
