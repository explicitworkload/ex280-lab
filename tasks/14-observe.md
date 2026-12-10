# 14 — Troubleshoot, then check the console

## Scenario

A deployment was applied with a missing image tag and a missing config key. Repair it, using the cluster's events and logs, then confirm the same picture in the web console.

## Setup

This is the one task with a starter state. It only writes namespace `ex280-fix`.

```bash
./tasks/setup/14-broken-app.sh
```

Running that script again puts the broken image and the missing key back.

## Constraints

- Deployment `ex280-app` in `ex280-fix` becomes available.
- Image uses `quay.io/openshift/origin-hello-openshift` with a tag that exists. The tag `ex280-missing-tag` is the broken one.
- ConfigMap `ex280-app-config` has key `MESSAGE` set to `repaired`.
- The container still reads env `MESSAGE` from that key.
- Use `oc describe`, `oc logs`, and `oc get events` while you repair it. `oc adm top` shows node and pod usage when metrics are available.

## Done when

- The deployment is available, the image tag is real, and `MESSAGE=repaired`.

## Console checklist

The grader does not click the console. Do this yourself and tick it off:

- [ ] Open https://console-openshift-console.apps.ocp.76rfz.sandbox502.opentlc.com as `admin`.
- [ ] Administration → Cluster Settings shows version 4.22.
- [ ] Observe → Alerting loads the alert list.
- [ ] Workloads → Deployments in project `ex280-fix` shows the failing deployment and its events before the repair.
- [ ] Open the pod logs and the deployment YAML tab.
- [ ] After the repair, the deployment shows a ready pod.

## Grade

```bash
./verify/check.sh 14
```

Answer key, after you try: [solutions/14-observe.md](../solutions/14-observe.md) and [solutions/14-observe.sh](../solutions/14-observe.sh).
