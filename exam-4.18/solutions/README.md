# Answer keys

The repository guide is [README](../../README.md). Try the task before you open these. Scripts source `lib/common.sh` from the repository root and pin `--context` from `cluster.env`. Task 02 appends `e418-htpasswd` and refuses to patch OAuth when `rhbk` is missing. Nothing here removes the default `self-provisioner` group or deletes `kubeadmin`.

| Task | Walkthrough | Script |
| --- | --- | --- |
| 01 | [01-exam-access.md](01-exam-access.md) | none |
| 02 | [02-htpasswd.md](02-htpasswd.md) | [02-htpasswd.sh](02-htpasswd.sh) |
| 03 | [03-cluster-rbac.md](03-cluster-rbac.md) | [03-cluster-rbac.sh](03-cluster-rbac.sh) |
| 04 | [04-project-rbac.md](04-project-rbac.md) | [04-project-rbac.sh](04-project-rbac.sh) |
| 05 | [05-groups.md](05-groups.md) | [05-groups.sh](05-groups.sh) |
| 06 | [06-quotas.md](06-quotas.md) | [06-quotas.sh](06-quotas.sh) |
| 07 | [07-route.md](07-route.md) | [07-route.sh](07-route.sh) |
| 08 | [08-secret.md](08-secret.md) | [08-secret.sh](08-secret.sh) |
| 09 | [09-serviceaccount.md](09-serviceaccount.md) | [09-serviceaccount.sh](09-serviceaccount.sh) |
| 10 | [10-deploy.md](10-deploy.md) | [10-deploy.sh](10-deploy.sh) |
| 11 | [11-network-policy.md](11-network-policy.md) | [11-network-policy.sh](11-network-policy.sh) |
| 12 | [12-operator.md](12-operator.md) | [12-operator.sh](12-operator.sh) |
| 13 | [13-cronjob.md](13-cronjob.md) | [13-cronjob.sh](13-cronjob.sh) |
| 14 | [14-helm.md](14-helm.md) | [14-helm.sh](14-helm.sh) |
| 15 | [15-template.md](15-template.md) | [15-template.sh](15-template.sh) |
| 17 | [17-probes.md](17-probes.md) | [17-probes.sh](17-probes.sh) |
| 18 | [18-scale-hpa.md](18-scale-hpa.md) | [18-scale-hpa.sh](18-scale-hpa.sh) |
| 19 | [19-rollback.md](19-rollback.md) | [19-rollback.sh](19-rollback.sh) |
| 20 | [20-imagestream.md](20-imagestream.md) | [20-imagestream.sh](20-imagestream.sh) |
| 21 | [21-storage.md](21-storage.md) | [21-storage.sh](21-storage.sh) |
| 22 | [22-statefulset.md](22-statefulset.md) | [22-statefulset.sh](22-statefulset.sh) |
| 23 | [23-scheduling.md](23-scheduling.md) | [23-scheduling.sh](23-scheduling.sh) |
| 24 | [24-cluster-inspect.md](24-cluster-inspect.md) | none |
| 25 | [25-cleanup.md](25-cleanup.md) | `E418_CLEANUP=yes ./25-cleanup.sh` |

See [../4.18-vs-4.22.md](../4.18-vs-4.22.md).
