# 17 — Health probes

This was on the EX280 4.14 blueprint. It is not a 4.18 or 4.22 objective. Walkthrough for [17-probes.sh](17-probes.sh) and [17-probe.yaml](17-probe.yaml).

A probe is a request kubelet sends to the container. The liveness probe restarts the container after `failureThreshold` failures. The readiness probe removes the pod from Service endpoints until it succeeds.

`quay.io/openshift/origin-hello-openshift:latest` serves HTTP on port 8080. The probe `port: http` uses the named container port. `initialDelaySeconds` waits before the first check. `timeoutSeconds` is how long one check may take. `periodSeconds` is the time between checks. `failureThreshold: 3` means three failed checks in a row.

```bash
oc apply -f exam-4.18/solutions/17-probe.yaml
oc -n e418-probes rollout status deployment/e418-probe
```

## Check

```bash
./exam-4.18/verify/check.sh 17
```
