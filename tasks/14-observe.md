# 14 — Troubleshoot, then check the console

## Scenario

Three deployments in one project fail for different reasons: a missing image tag and config key, whitespace in the image field, and a service account that is not allowed to run as uid 1000. Repair them from events and logs, then confirm the same picture in the web console.

## Setup

This is the one task with a starter state. It only writes namespace `ex280-fix`.

```bash
./tasks/setup/14-broken-app.sh
```

Running that script again puts all three faults back.

## Constraints

- Deployment `ex280-app` in `ex280-fix` becomes available.
- Its image uses `quay.io/openshift/origin-hello-openshift` with a tag that exists. The tag `ex280-missing-tag` is the broken one.
- ConfigMap `ex280-app-config` has key `MESSAGE` set to `repaired`. The container still reads env `MESSAGE` from that key.
- Deployment `ex280-app-space` becomes available. Its image is exactly `quay.io/openshift/origin-hello-openshift:latest`, with no leading or trailing space. The starter image has a trailing space, which makes the pull fail.
- Deployment `ex280-app-scc` uses service account `ex280-fix-runner` and `runAsUser: 1000`. Grant SCC `anyuid` to `system:serviceaccount:ex280-fix:ex280-fix-runner` so the pod can start. The deployment stays on that account and that uid.
- Use `oc describe`, `oc logs`, and `oc get events` while you repair them. `oc adm top` shows node and pod usage when metrics are available.

## Done when

- All three deployments are available.
- `ex280-app` has a real image tag and `MESSAGE=repaired`.
- `ex280-app-space` has no extra space in the image field.
- `ex280-app-scc` is running as uid 1000 and its service account can use `anyuid`.

## Console checklist

The grader does not click the console. Do this yourself and tick it off:

- [ ] Open `https://console-openshift-console.<APPS_DOMAIN>` from `cluster.env`.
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
