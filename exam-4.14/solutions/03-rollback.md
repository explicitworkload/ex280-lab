# 03 — Roll back a failed deployment

Walkthrough for [03-rollback.sh](03-rollback.sh) and [03-roll.yaml](03-roll.yaml).

Apply the good image first and wait until it is available. That creates revision 1. Changing the image creates a new replica set and a new revision. `e414-missing-tag` is not a published tag, so the new pods stay in `ImagePullBackOff`. `oc rollout undo` points the deployment back at the previous pod template. The bad replica set remains so you can see the history.

```bash
oc apply -f exam-4.14/solutions/03-roll.yaml
oc -n e414-release rollout status deployment/e414-roll
oc -n e414-release set image deployment/e414-roll \
  hello=quay.io/openshift/origin-hello-openshift:e414-missing-tag
oc -n e414-release rollout undo deployment/e414-roll
oc -n e414-release rollout status deployment/e414-roll
oc -n e414-release rollout history deployment/e414-roll
```

Undo without a revision number uses the previous revision. `oc rollout undo deployment/e414-roll --to-revision=1` picks a specific one. Run undo after the bad image is recorded. If you undo before `set image` finishes creating the new replica set, the history may show only one revision and the grade fails.

`oc apply -f` on a later run resets the image to `latest` as well. The script then sets the missing tag and undoes again, so a second run still leaves two replica sets.

## Check

```bash
./exam-4.14/verify/check.sh 03
```
