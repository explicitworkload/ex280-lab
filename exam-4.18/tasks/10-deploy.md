# 10 — Deploy, then update the replica count

## Scenario

Publish the hello application from a manifest, then change that deployment from one replica to two without recreating the project.

## Constraints

- Project `e418-app`.
- Deployment `e418-hello` and Service `e418-hello` as described in tasks 07 and 08.
- The live replica count is `2`.
- The deployment is available. The container image still contains `origin-hello-openshift`.

Creating the objects and then running `oc scale` is the update. Applying a manifest that already says two replicas also meets the end state.

## Done when

- The service exists and two replicas are ready.

## Grade

```bash
./exam-4.18/verify/check.sh 10
```

Answer key, after you try: [solutions/10-deploy.md](../solutions/10-deploy.md) and [solutions/10-deploy.sh](../solutions/10-deploy.sh).
