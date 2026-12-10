# 04 — Project permissions

Walkthrough for [04-project-rbac.sh](04-project-rbac.sh).

`add-role-to-user` binds the user directly. Task 05 binds groups in other projects. A user can have both. In `e418-app` only the user bindings matter.

```bash
oc new-project e418-app --skip-config-write
oc adm policy add-role-to-user view e418-guest -n e418-app
oc adm policy add-role-to-user edit e418-builder -n e418-app
oc auth can-i get pods -n e418-app --as=e418-guest
oc auth can-i create deployments -n e418-app --as=e418-guest
oc auth can-i create deployments -n e418-app --as=e418-builder
oc auth can-i create rolebindings -n e418-app --as=e418-builder
```

The guest checks are `yes` then `no`. The builder checks are `yes` then `no`. If task 05 has already put these users in groups, add `--as-group` for each group they belong to. The grader does that.

## Check

```bash
./exam-4.18/verify/check.sh 04
```
