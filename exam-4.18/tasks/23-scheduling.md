# 23 — Placement and a toleration

Taints and pod placement were not named on the published 4.14, 4.18, or 4.22 objective lists. They show up in the 4.14 course notes and in [exam-4.14 task 07](../../exam-4.14/tasks/07-scheduling.md). This task is included so the 4.14 set is not missing from this folder.

## Scenario

Run a pod on a worker that is not a control-plane node and not the GPU node. Record a toleration for a lab taint. Do not add that taint to any node.

## Constraints

- Namespace `e418-place`.
- Deployment `e418-place`, container name `hello`, image `quay.io/openshift/origin-hello-openshift:latest`, port `8080`, label `app=e418-place`, one replica, task 17 resource sizes.
- Required node affinity: the node has label `node-role.kubernetes.io/worker`, and it does not have `node-role.kubernetes.io/control-plane` or `node-role.kubernetes.io/gpu`.
- Toleration: key `e418.lab/schedule`, operator `Exists`, effect `NoSchedule`.
- No node has a taint with key `e418.lab/schedule`.

A toleration does not place the pod. Do not taint a node on this shared sandbox.

## Done when

- The pod is running on a worker that matches the affinity, the toleration is present, and the lab taint is absent.

## Grade

```bash
./exam-4.18/verify/check.sh 23
```

Answer key, after you try: [solutions/23-scheduling.md](../solutions/23-scheduling.md) and [solutions/23-scheduling.sh](../solutions/23-scheduling.sh).
