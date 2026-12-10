# 08 — Secret used by a deployment

Walkthrough for [08-secret.sh](08-secret.sh) and [08-hello.yaml](08-hello.yaml).

`stringData` stores the password as text. OpenShift saves it base64 in `data`. The container does not get `value: e418-db-pass`. It gets `valueFrom.secretKeyRef` so a later password change is a secret update plus a rollout, not a rewrite of the deployment spec.

```bash
oc apply -f exam-4.18/solutions/08-hello.yaml
oc -n e418-app rollout status deployment/e418-hello
oc set env deployment/e418-hello --from=secret/e418-db -n e418-app
```

The manifest already sets the env var. `oc set env --from` is the other way, and it also copies every key in the secret.

## Check

```bash
./exam-4.18/verify/check.sh 08
```
