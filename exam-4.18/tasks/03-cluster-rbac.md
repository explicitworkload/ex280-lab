# 03 — Cluster permissions

## Scenario

Give one user authority over the cluster, give a second user the right to create projects, and leave a third user with neither. Do not take project creation away from everyone else, and do not delete `kubeadmin`.

## Constraints

- Users `e418-ops`, `e418-builder`, and `e418-guest`. They are user records for `oc auth can-i`. This task does not add them to the HTPasswd file.
- `e418-ops` is bound to `cluster-admin`.
- `e418-builder` is bound to `self-provisioner` and is not `cluster-admin`.
- `e418-guest` is neither.
- Do not set `rbac.authorization.kubernetes.io/autoupdate=false` on `self-provisioner`.
- If that binding already has group `system:authenticated` or `system:authenticated:oauth`, leave the group there. If this sandbox has no such group, do not add one.
- Do not delete `secret/kubeadmin` in `kube-system`.

An exam cluster can remove the authenticated group and then delete `kubeadmin`, because that cluster is disposable. This sandbox is not.

## Done when

- `e418-ops` can get nodes.
- `e418-builder` can create `projectrequests` and cannot get nodes.
- `e418-guest` can do neither.
- `self-provisioner` is not pinned with `autoupdate=false`. Any group still on it is one of the two authenticated groups.

## Grade

```bash
./exam-4.18/verify/check.sh 03
```

Answer key, after you try: [solutions/03-cluster-rbac.md](../solutions/03-cluster-rbac.md) and [solutions/03-cluster-rbac.sh](../solutions/03-cluster-rbac.sh).
