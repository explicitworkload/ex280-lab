# 14 — Troubleshoot, then check the console

Walkthrough for the repair in [14-observe.sh](14-observe.sh) and [14-fix.yaml](14-fix.yaml). The broken starting point is [tasks/setup/14-broken-app.sh](../tasks/setup/14-broken-app.sh).

The starter project has three deployments. Each one fails for a different reason.

## 1. Seed the broken apps

```bash
./tasks/setup/14-broken-app.sh
```

That creates namespace `ex280-fix` and:

- `ex280-app`, image tag `ex280-missing-tag`, env `MESSAGE` from config map key `MESSAGE`. The config map has no `MESSAGE` key.
- `ex280-app-space`, image `quay.io/openshift/origin-hello-openshift:latest` with a trailing space.
- `ex280-app-scc`, service account `ex280-fix-runner`, `runAsUser: 1000`, and no `anyuid` grant.

Running the setup script again puts those faults back. It does not remove an `anyuid` grant you already added.

## 2. Read the events before changing anything

```bash
oc -n ex280-fix get pods
oc -n ex280-fix get events --sort-by=.lastTimestamp
oc -n ex280-fix describe pod -l app=ex280-app
oc -n ex280-fix get deploy ex280-app-space -o jsonpath='{.spec.template.spec.containers[0].image}{"\n"}' | cat -A
```

You should see:

- `ErrImagePull` for tag `ex280-missing-tag`
- `CreateContainerConfigError` because config map key `MESSAGE` is missing
- `ErrImagePull` or `InvalidImageName` on `ex280-app-space` because of the space
- a pending `ex280-app-scc` pod because uid 1000 is not allowed for `ex280-fix-runner`

`cat -A` prints the trailing space as a visible character. The YAML looks correct until you check the raw string.

## 3. Repair

[14-fix.yaml](14-fix.yaml) sets the real image, `MESSAGE: repaired`, and the space-free image. The SCC deployment stays on `ex280-fix-runner` with uid 1000. The script grants `anyuid` to the full service account name, then applies the file:

```bash
oc adm policy add-scc-to-user anyuid system:serviceaccount:ex280-fix:ex280-fix-runner
oc apply -f solutions/14-fix.yaml
oc -n ex280-fix rollout status deployment/ex280-app
oc -n ex280-fix rollout status deployment/ex280-app-space
oc -n ex280-fix rollout status deployment/ex280-app-scc
```

## Check

```bash
./verify/check.sh 14
```
