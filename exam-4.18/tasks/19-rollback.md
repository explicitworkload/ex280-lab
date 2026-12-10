# 19 — Roll back a failed deployment

This was on the EX280 4.14 blueprint as "roll back failed deployments." The 4.18 and 4.22 lists still say "update application deployments," which task 10 covers, but they dropped the explicit rollback bullet. The same drill lives in [exam-4.14 task 03](../../exam-4.14/tasks/03-rollback.md).

## Scenario

Ship a good revision, point the container at an image tag that does not exist, then return to the last good revision.

## Constraints

- Namespace `e418-release`.
- Deployment `e418-roll`, container name `hello`, label `app=e418-roll`, one replica, task 17 resource sizes.
- First image: `quay.io/openshift/origin-hello-openshift:latest`. Wait until that revision is available.
- Then set the image to `quay.io/openshift/origin-hello-openshift:e418-missing-tag`.
- Roll the deployment back. The running image must be the `latest` tag again, not `e418-missing-tag`.
- Leave the failed revision in the replica set history.

## Done when

- The deployment is available on `origin-hello-openshift:latest` and more than one replica set exists for it.

## Grade

```bash
./exam-4.18/verify/check.sh 19
```

Answer key, after you try: [solutions/19-rollback.md](../solutions/19-rollback.md) and [solutions/19-rollback.sh](../solutions/19-rollback.sh).
