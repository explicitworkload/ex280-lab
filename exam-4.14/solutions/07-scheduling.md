# 07 — Placement and a toleration

Walkthrough for [07-scheduling.sh](07-scheduling.sh) and [07-place.yaml](07-place.yaml).

Required node affinity keeps the pod on a node labeled `node-role.kubernetes.io/worker`. A compact cluster's control-plane nodes also have that label, and the grade accepts them. This sandbox also has a GPU worker. You can add a `DoesNotExist` rule for `node-role.kubernetes.io/gpu` if you want to keep the pod off that node. The grade does not require it.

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
