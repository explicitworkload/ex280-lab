# 07 — Placement and a toleration

Walkthrough for [07-scheduling.sh](07-scheduling.sh) and [07-place.yaml](07-place.yaml).

Required node affinity is a filter. The pod runs only on a node that has `node-role.kubernetes.io/worker` and does not have `node-role.kubernetes.io/control-plane` or `node-role.kubernetes.io/gpu`. On this sandbox the control-plane nodes are also labeled `worker`, so the worker label alone would still allow a master. The `DoesNotExist` expressions keep the pod off those nodes and off the GPU node.

A toleration does not place the pod. It only says the pod may run on a node that carries a matching taint. The key `e414.lab/schedule` is not on any node, so this toleration currently changes nothing about scheduling. It is here so you can see the object the exam-style step would require.

Do not run these on this sandbox:

```bash
oc adm taint nodes <worker> e414.lab/schedule=reserve:NoSchedule
oc adm taint nodes <worker> e414.lab/schedule=reserve:NoSchedule-
```

The first command stops new pods that lack the toleration from landing on that worker. DaemonSets and other new system pods are included. The trailing `-` removes the taint. This cluster is shared, so the script never taints a node.

```bash
oc apply -f exam-4.14/solutions/07-place.yaml
oc -n e414-place rollout status deployment/e414-place
oc -n e414-place get pod -l app=e414-place -o wide
```

The node in that list should be a worker. `oc describe node <name>` should not show `e414.lab/schedule`.

## Check

```bash
./exam-4.14/verify/check.sh 07
```
