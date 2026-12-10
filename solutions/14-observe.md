# 14 — Troubleshoot, then check the console

Walkthrough for the repair in [14-observe.sh](14-observe.sh) and [14-fix.yaml](14-fix.yaml). The broken starting point is [tasks/setup/14-broken-app.sh](../tasks/setup/14-broken-app.sh).

The starter deployment has two independent faults. Fixing only one of them still leaves the pod unready.

## 1. Seed the broken app

```bash
./tasks/setup/14-broken-app.sh
```

That creates namespace `ex280-fix`, config map `ex280-app-config` with a `NOTE` key and no `MESSAGE` key, and `Deployment/ex280-app`. The container image tag is `ex280-missing-tag`, which does not exist. The container also sets env `MESSAGE` from `configMapKeyRef` key `MESSAGE`.

Running the setup script again puts both faults back.

## 2. Read the events before changing anything

```bash
oc -n ex280-fix describe deployment ex280-app
oc -n ex280-fix get pods
oc -n ex280-fix describe pod -l app=ex280-app
oc -n ex280-fix get events --sort-by=.lastTimestamp
```

You should see two different reasons:

- `ImagePullBackOff` or `ErrImagePull` for tag `ex280-missing-tag`
- `CreateContainerConfigError` because config map key `MESSAGE` is missing

`oc logs` stays empty while the container has not started. `oc adm top pods -n ex280-fix` and `oc adm top nodes` show usage once metrics are available. A pod that never starts has no usage to show.

In the web console, open the deployment in project `ex280-fix`, then the Events tab, the pod log, and the YAML tab. The checklist in [tasks/14-observe.md](../tasks/14-observe.md) is the console half of this task. The grader does not click the console.

## 3. Repair both faults

[14-fix.yaml](14-fix.yaml) keeps the same Deployment name, label, and `MESSAGE` env reference, and changes two fields:

- image `quay.io/openshift/origin-hello-openshift:latest`
- config map data `MESSAGE: repaired`

```bash
oc apply -f solutions/14-fix.yaml
oc -n ex280-fix rollout status deployment/ex280-app
```

The readiness probe requests `GET /` on port `http`. The pod becomes Ready only after the image pulls and the process answers.

## Check

```bash
oc -n ex280-fix get events --sort-by=.lastTimestamp | tail
./verify/check.sh 14
```
