# Answer keys

The repository guide is [README](../README.md). Try the task before you open these. Each walkthrough explains the steps. The matching shell script is the same procedure, pinned to the context in `cluster.env`, and it refuses to patch `oauth/cluster` in a way that drops the provider named by `PRESERVE_IDP` when that provider is already on the cluster.

| Task | Walkthrough | Script |
| --- | --- | --- |
| 01 | [01-htpasswd.md](01-htpasswd.md) | [01-htpasswd.sh](01-htpasswd.sh) |
| 02 | [02-users-rbac.md](02-users-rbac.md) | [02-users-rbac.sh](02-users-rbac.sh) |
| 03 | [03-self-service.md](03-self-service.md) | [03-self-service.sh](03-self-service.sh) |
| 04 | [04-manifests.md](04-manifests.md) | [04-manifests.sh](04-manifests.sh) |
| 05 | [05-secrets-configmaps.md](05-secrets-configmaps.md) | [05-secrets-configmaps.sh](05-secrets-configmaps.sh) |
| 06 | [06-kustomize.md](06-kustomize.md) | [06-kustomize.sh](06-kustomize.sh) |
| 07 | [07-templates-helm.md](07-templates-helm.md) | [07-templates-helm.sh](07-templates-helm.sh) |
| 08 | [08-tls-routes.md](08-tls-routes.md) | [08-tls-routes.sh](08-tls-routes.sh) |
| 09 | [09-network-policy.md](09-network-policy.md) | [09-network-policy.sh](09-network-policy.sh) |
| 10 | [10-loadbalancer.md](10-loadbalancer.md) | [10-loadbalancer.sh](10-loadbalancer.sh) |
| 11 | [11-app-security.md](11-app-security.md) | [11-app-security.sh](11-app-security.sh) |
| 12 | [12-jobs.md](12-jobs.md) | [12-jobs.sh](12-jobs.sh) |
| 13 | [13-operators.md](13-operators.md) | [13-operators.sh](13-operators.sh) |
| 14 | [14-observe.md](14-observe.md) | [14-observe.sh](14-observe.sh) |
| 15 | [15-cleanup.md](15-cleanup.md) | `EX280_CLEANUP=yes ./15-cleanup.sh` |

[reset-lab-idp.md](reset-lab-idp.md) explains `EX280_RESET_IDP=yes ./reset-lab-idp.sh`, which removes only the HTPasswd provider.

The project request template in task 03 becomes the template for every new project on this cluster. The template keeps the admin `RoleBinding`. Task 15 clears `spec.projectRequestTemplate` on `project.config.openshift.io/cluster`.
