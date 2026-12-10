# 03 — Cluster permissions

Walkthrough for [03-cluster-rbac.sh](03-cluster-rbac.sh).

`oc adm policy add-cluster-role-to-user` grants that ClusterRole to the user. `cluster-admin` can read and change cluster objects, including nodes. `self-provisioner` can create `projectrequests`. It cannot list nodes.

On OpenShift 4.22 the bootstrap binding named `cluster-admin` has `rbac.authorization.kubernetes.io/autoupdate=true`. The client does not edit that binding, because the controller would put it back to `system:masters`. The same command creates another binding, usually `cluster-admin-1`, with your user as the subject. That still grants `cluster-admin`.

These three names are User objects only. They have no HTPasswd identity, so they cannot log in. `oc auth can-i --as=` still evaluates the binding. Parent task 01 is where login users are created.

```bash
oc create user e418-ops --dry-run=client -o yaml | oc apply -f -
oc create user e418-builder --dry-run=client -o yaml | oc apply -f -
oc create user e418-guest --dry-run=client -o yaml | oc apply -f -
oc adm policy add-cluster-role-to-user cluster-admin e418-ops
oc adm policy add-cluster-role-to-user self-provisioner e418-builder
```

Check:

```bash
oc auth can-i get nodes --as=e418-ops
oc auth can-i create projectrequests.project.openshift.io --as=e418-builder
oc auth can-i get nodes --as=e418-builder
oc auth can-i get nodes --as=e418-guest
oc get clusterrolebinding self-provisioner -o yaml
```

If `self-provisioner` has a Group subject, it should be `system:authenticated` or `system:authenticated:oauth`. That group is why ordinary users can create projects. This sandbox may not have the binding at all. Do not create the authenticated group just to match a textbook. Do not set `autoupdate` to `false`.

## Commands that belong on a disposable exam cluster only

Do not run these here:

```bash
oc annotate clusterrolebinding self-provisioner \
  rbac.authorization.kubernetes.io/autoupdate=false --overwrite
oc adm policy remove-cluster-role-from-group self-provisioner system:authenticated:oauth
oc delete secret kubeadmin -n kube-system
```

The annotation stops the controller from putting the group back. Removing the group means nobody can create a project unless you add `self-provisioner` to that user. Deleting `secret/kubeadmin` removes the kubeadmin identity. If a task tells you to remove the kubeadmin user, first confirm that another account has `cluster-admin` and that you can log in as that account. Otherwise you lose access to the cluster for the rest of the exam. On a shared cluster, leave that secret in place.

## Check

```bash
./exam-4.18/verify/check.sh 03
```
