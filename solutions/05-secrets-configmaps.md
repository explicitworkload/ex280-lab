# 05 — Secrets and config maps

Walkthrough for [05-secrets-configmaps.sh](05-secrets-configmaps.sh).

The greeting is ordinary configuration. The token is a secret. Both are injected twice: once as environment variables, and once as files.

## 1. Create the objects

```bash
oc -n ex280-shop create configmap ex280-hello-config \
  --from-literal=GREETING=welcome \
  --dry-run=client -o yaml | oc apply -f -
oc -n ex280-shop create secret generic ex280-hello-secret \
  --from-literal=APP_TOKEN=lab-token-280 \
  --dry-run=client -o yaml | oc apply -f -
```

`--from-literal` sets one key. The config map stores `GREETING` in clear text. The secret stores `APP_TOKEN` base64-encoded at rest. `--dry-run=client | oc apply` updates the object if you change the value later.

## 2. Inject them as environment variables

```bash
oc -n ex280-shop set env deployment/ex280-hello --from=configmap/ex280-hello-config
oc -n ex280-shop set env deployment/ex280-hello --from=secret/ex280-hello-secret
```

`--from` is a single flag, so each source needs its own command. The key name becomes the environment variable name: `GREETING` from the config map and `APP_TOKEN` from the secret. The pod spec stores a reference, not a copy of the value. `oc set env` rolls the deployment.

## 3. Mount them as files

```bash
oc -n ex280-shop set volume deployment/ex280-hello \
  --add --overwrite --name=ex280-config \
  --type=configmap --configmap-name=ex280-hello-config \
  --mount-path=/etc/ex280/config
oc -n ex280-shop set volume deployment/ex280-hello \
  --add --overwrite --name=ex280-secret \
  --type=secret --secret-name=ex280-hello-secret \
  --mount-path=/etc/ex280/secret
```

Each mount creates a volume and a volume mount. Inside the pod, `/etc/ex280/config/GREETING` and `/etc/ex280/secret/APP_TOKEN` are files. `--overwrite` lets you rerun the command against the same volume name.

## 4. Wait for the rollout

```bash
oc -n ex280-shop rollout status deployment/ex280-hello
```

A new ReplicaSet has to become ready before the new env and mounts are the ones serving traffic.

## Check

```bash
oc -n ex280-shop set env deployment/ex280-hello --list
./verify/check.sh 05
```
