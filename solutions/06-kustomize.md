# 06 — Kustomize overlay

Walkthrough for [06-kustomize.sh](06-kustomize.sh) and the tree under [06-kustomize](06-kustomize).

Kustomize keeps a base that describes the app, and an overlay that changes a few fields. You apply the overlay, not the base.

## 1. Base

`solutions/06-kustomize/base` contains the task 04 service and edge route, plus the task 05 config map, secret, environment variables, and volume mounts. The deployment still has `replicas: 1`. `kustomization.yaml` sets `namespace: ex280-shop`, so every resource is created there.

The container is named `hello`. The overlay patch matches on that name.

## 2. Overlay

`solutions/06-kustomize/overlay/kustomization.yaml` points at `../base` and adds one patch. The patch is a partial Deployment:

```yaml
spec:
  replicas: 2
  template:
    spec:
      containers:
      - name: hello
        env:
        - name: OVERLAY
          value: edge
```

Kustomize strategic-merge patches lists by key. Container lists merge on `name`, and environment lists merge on `name`, so this adds `OVERLAY=edge` and leaves `GREETING` and `APP_TOKEN` in place. `replicas: 2` replaces the base value of 1.

## 3. Apply the overlay

```bash
oc apply -k solutions/06-kustomize/overlay
oc -n ex280-shop rollout status deployment/ex280-hello
```

`oc apply -k` builds the overlay and applies the result. Applying the base by itself would put the replica count back to 1 and drop `OVERLAY`.

## Check

```bash
oc -n ex280-shop get deployment ex280-hello -o jsonpath='{.spec.replicas}{"\n"}'
./verify/check.sh 06
```

Tasks 04 and 05 should still pass. The service, route, config map, and secret are part of the same overlay.
