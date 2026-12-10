# 19 — Roll back a failed deployment

This was on the EX280 4.14 blueprint as "roll back failed deployments." The later lists keep "update application deployments" and drop that bullet. Walkthrough for [19-rollback.sh](19-rollback.sh) and [19-roll.yaml](19-roll.yaml).

Wait for the good revision before you change the image. `e418-missing-tag` does not exist, so that rollout does not become available. `rollout undo` returns to the previous revision and leaves the failed replica set in the history.

```bash
oc apply -f exam-4.18/solutions/19-roll.yaml
oc -n e418-release rollout status deployment/e418-roll
oc -n e418-release set image deployment/e418-roll \
  hello=quay.io/openshift/origin-hello-openshift:e418-missing-tag
oc -n e418-release rollout undo deployment/e418-roll
oc -n e418-release rollout status deployment/e418-roll
```

## Check

```bash
./exam-4.18/verify/check.sh 19
```
