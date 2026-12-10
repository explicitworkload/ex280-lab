# 25 — Remove the 4.18 drills

## Scenario

Remove the `e418` users, groups, projects, HTPasswd provider, project template, and the cluster role subjects added for them. Leave every other identity provider, including `ex280-htpasswd` if it is present, and leave `cluster-admin` and `self-provisioner` otherwise as they are.

## Constraints

- The cleanup script must refuse to run unless `E418_CLEANUP=yes`.
- Remove user `e418-ops` from `cluster-admin` and user `e418-builder` from `self-provisioner`. Do not delete those ClusterRoleBindings.
- Remove the `anyuid` grant for `system:serviceaccount:e418-secure:e418-worker`.
- Delete users `e418-ops`, `e418-builder`, and `e418-guest`, and groups `e418-developers` and `e418-leads`.
- Delete every namespace whose name starts with `e418-`.
- Remove identity provider `e418-htpasswd` and secret `e418-htpasswd`. Leave every other provider. Restart OAuth only if that provider or secret was present.
- If `projectRequestTemplate` is `e418-project-request`, put back the previous template name saved when task 15 ran. If none was saved, clear the field. Delete the template. Do not clear the field when it names a different template.
- Uninstall the grafana subscription in `e418-operators` before deleting that namespace. Do not delete CRDs.

## Done when

- Those users, groups, and `e418-` namespaces are gone.
- Provider `e418-htpasswd`, its secret, and template `e418-project-request` are gone. `projectRequestTemplate` does not still name that template. Every other identity provider remains.
- `e418-ops` is not a subject of `cluster-admin`, and `e418-builder` is not a subject of `self-provisioner`.
- `self-provisioner` is not pinned off. A missing binding is fine. A binding that still has groups must include `system:authenticated` or `system:authenticated:oauth`.

## Grade

```bash
E418_CLEANUP=yes ./exam-4.18/solutions/25-cleanup.sh
./exam-4.18/verify/check.sh 25
```

Answer key: [solutions/25-cleanup.md](../solutions/25-cleanup.md) and [solutions/25-cleanup.sh](../solutions/25-cleanup.sh).
