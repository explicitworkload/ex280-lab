# 03 — Roll back a failed deployment

## Scenario

Ship a good revision, point the container at an image tag that does not exist, then return to the last good revision.

## Constraints

- Namespace `e414-release`.
- Deployment `e414-roll`, container name `hello`, label `app=e414-roll`, one replica, the same resource sizes as task 01.
- First image: `quay.io/openshift/origin-hello-openshift:latest`. Wait until that revision is available.
- Then set the image to `quay.io/openshift/origin-hello-openshift:e414-missing-tag`.
- Roll the deployment back. The running image must be the `latest` tag again, not `e414-missing-tag`.
- Leave the failed revision in the replica set history so the rollback is visible.

## Done when

- The deployment is available on `origin-hello-openshift:latest` and more than one replica set exists for it.

## Grade

```bash
./exam-4.14/verify/check.sh 03
```

Answer key, after you try: [solutions/03-rollback.md](../solutions/03-rollback.md) and [solutions/03-rollback.sh](../solutions/03-rollback.sh).
