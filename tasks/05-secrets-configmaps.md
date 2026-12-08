# 05 — Secrets and config maps

## Scenario

The hello deployment needs a greeting and a token, both as environment variables and as files.

## Constraints

- ConfigMap `ex280-hello-config` in `ex280-shop`, key `GREETING`, value `welcome`.
- Secret `ex280-hello-secret` in `ex280-shop`, key `APP_TOKEN`, value `lab-token-280`.
- On container `hello`:
  - env `GREETING` from that config map key
  - env `APP_TOKEN` from that secret key
  - mount the config map at `/etc/ex280/config`
  - mount the secret at `/etc/ex280/secret`
- Roll the deployment so the available pods use this spec.

## Done when

- The deployment is available and the env vars and mount paths point at those objects.

## Grade

```bash
./verify/check.sh 05
```

Answer key, after you try: [solutions/05-secrets-configmaps.md](../solutions/05-secrets-configmaps.md) and [solutions/05-secrets-configmaps.sh](../solutions/05-secrets-configmaps.sh).
