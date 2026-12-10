# 01 — Health probes

Walkthrough for [01-probes.sh](01-probes.sh) and [01-probe.yaml](01-probe.yaml).

A probe is a request kubelet sends to the container. The liveness probe restarts the container after `failureThreshold` failures. The readiness probe removes the pod from Service endpoints until it succeeds. Neither probe changes scheduling.

`quay.io/openshift/origin-hello-openshift:latest` serves HTTP on port 8080. The probe `port: http` uses the named container port from the same container. Pointing either probe at a closed port makes the pod restart or stay unready.

`initialDelaySeconds` waits before the first check, so a slow start is not counted as a failure. `timeoutSeconds` is how long one check may take. `periodSeconds` is the time between checks. `failureThreshold: 3` means three failed checks in a row before the action (restart, or not-ready).

```bash
oc apply -f exam-4.14/solutions/01-probe.yaml
oc -n e414-probes rollout status deployment/e414-probe
oc -n e414-probes get deploy e414-probe -o jsonpath='{.spec.template.spec.containers[0].livenessProbe}'
```

## Check

```bash
./exam-4.14/verify/check.sh 01
```
