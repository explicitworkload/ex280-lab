# 05 — Two projects and two groups

Walkthrough for [05-groups.sh](05-groups.sh).

`edit` can change workloads. It cannot create RoleBindings. `admin` on a project can. Binding the group, not the user, is what the task asks for. A user in the group receives the role on the next token, and when you pass the group to impersonation.

```bash
oc new-project e418-front --skip-config-write
oc new-project e418-back --skip-config-write
oc adm groups new e418-developers e418-guest
oc adm groups new e418-leads e418-builder
oc adm policy add-role-to-group edit e418-developers -n e418-front
oc adm policy add-role-to-group admin e418-leads -n e418-front
oc adm policy add-role-to-group admin e418-leads -n e418-back
```

`--skip-config-write` leaves your kubeconfig on the admin context. If a group already exists, `oc adm groups new` fails. The script then uses `oc adm groups add-users`.

Impersonation does not look up OpenShift groups by itself:

```bash
oc auth can-i get pods -n e418-front --as=e418-guest --as-group=e418-developers
oc auth can-i get pods -n e418-back --as=e418-guest --as-group=e418-developers
oc auth can-i create rolebindings -n e418-front --as=e418-guest --as-group=e418-developers
oc auth can-i create rolebindings -n e418-back --as=e418-builder --as-group=e418-leads
oc auth can-i get nodes --as=e418-builder
```

The front check is `yes`. The back check for the guest is `no`. The guest cannot create role bindings. The lead can, in both projects. The builder still cannot get nodes, because project `admin` is not `cluster-admin`.

## Check

```bash
./exam-4.18/verify/check.sh 05
```
