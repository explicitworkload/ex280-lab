# 07 — Placement and a toleration

## Scenario

Run a pod on a worker that is not a control-plane node and not the GPU node. Record a toleration for a lab taint. Do not add that taint to any node.

## Constraints

- Namespace `e414-place`.
- Deployment `e414-place`, container name `hello`, image `quay.io/openshift/origin-hello-openshift:latest`, port `8080`, label `app=e414-place`, one replica, task 01 resource sizes.
- Required node affinity: the node has label `node-role.kubernetes.io/worker`, and it does not have `node-role.kubernetes.io/control-plane` or `node-role.kubernetes.io/gpu`.
- Toleration: key `e414.lab/schedule`, operator `Exists`, effect `NoSchedule`.
- No node has a taint with key `e414.lab/schedule`.

A toleration lets a pod onto a tainted node. It does not by itself move the pod. This sandbox is shared. A `NoSchedule` taint on a control-plane node, or on the only worker that can run a DaemonSet, blocks new system pods. The solution shows the taint commands and does not run them.

## Done when

- The pod is running on a worker that matches the affinity, the toleration is present, and the lab taint is absent.

## Grade

```bash
./exam-4.14/verify/check.sh 07
```

Answer key, after you try: [solutions/07-scheduling.md](../solutions/07-scheduling.md) and [solutions/07-scheduling.sh](../solutions/07-scheduling.sh).
