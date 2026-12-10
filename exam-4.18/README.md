# EX280 4.18 practice

Start with the repository guide: [README](../README.md). It says which folder matches the version on your exam.

Original drills for the published EX280 4.18 objectives. These are not exam items. A reconstructed 4.18 paper was used only as a topic list. Its usernames, passwords, and answer steps are not in this folder.

The published 4.18 and 4.22 objective lists are the same skills. This folder is a full practice set for that list, with its own `e418` names. The parent `tasks/` directory is the same skills again for the 4.22 sandbox lab.

Tasks 17–24 were on the 4.14 blueprint (or, for placement, in the 4.14 course notes) and are not 4.18 or 4.22 objectives. They are appended here so this folder is not missing the [exam-4.14](../exam-4.14/README.md) drills. Each of those tasks says so at the top.

Comparison: [4.18-vs-4.22.md](4.18-vs-4.22.md).

## Safety

Scripts read [cluster.env](../cluster.env) and pass `--context` on every `oc` call.

- Objects use the prefix `e418`.
- Task 02 appends provider `e418-htpasswd` to the providers already on the cluster. It does not replace the identity provider list. If `admin` signs in through `rhbk`, set `PRESERVE_IDP=rhbk`.
- `kubeadmin` is not deleted. The default `self-provisioner` group is not removed.
- Nothing starts an upgrade, drains a node, or taints a node.

When you are finished:

```bash
E418_CLEANUP=yes ./exam-4.18/solutions/25-cleanup.sh
./exam-4.18/verify/check.sh 25
```

## Practice

Work as `admin`. Each task states the goal and the end state. After you try it, `solutions/` has the walkthrough and, where the task changes the cluster, the script.

| Task | File | Skill |
| --- | --- | --- |
| 01 | [tasks/01-exam-access.md](tasks/01-exam-access.md) | Exam workbench login versus this sandbox |
| 02 | [tasks/02-htpasswd.md](tasks/02-htpasswd.md) | HTPasswd provider beside the existing logins |
| 03 | [tasks/03-cluster-rbac.md](tasks/03-cluster-rbac.md) | Cluster-admin and self-provisioner |
| 04 | [tasks/04-project-rbac.md](tasks/04-project-rbac.md) | Project `view` and `edit` for users |
| 05 | [tasks/05-groups.md](tasks/05-groups.md) | Groups across two projects |
| 06 | [tasks/06-quotas.md](tasks/06-quotas.md) | Quota and limit range |
| 07 | [tasks/07-route.md](tasks/07-route.md) | Edge route with your certificate |
| 08 | [tasks/08-secret.md](tasks/08-secret.md) | Secret env on a deployment |
| 09 | [tasks/09-serviceaccount.md](tasks/09-serviceaccount.md) | Service account, role, SCC `anyuid` |
| 10 | [tasks/10-deploy.md](tasks/10-deploy.md) | Manifest deploy, then scale to 2 |
| 11 | [tasks/11-network-policy.md](tasks/11-network-policy.md) | Cross-namespace network policy |
| 12 | [tasks/12-operator.md](tasks/12-operator.md) | Install grafana-operator |
| 13 | [tasks/13-cronjob.md](tasks/13-cronjob.md) | CronJob |
| 14 | [tasks/14-helm.md](tasks/14-helm.md) | Helm release |
| 15 | [tasks/15-template.md](tasks/15-template.md) | Project request template |
| 17 | [tasks/17-probes.md](tasks/17-probes.md) | 4.14: liveness and readiness probes |
| 18 | [tasks/18-scale-hpa.md](tasks/18-scale-hpa.md) | 4.14: requests, scale, and autoscaling |
| 19 | [tasks/19-rollback.md](tasks/19-rollback.md) | 4.14: roll back a failed deployment |
| 20 | [tasks/20-imagestream.md](tasks/20-imagestream.md) | 4.14: image stream and trigger |
| 21 | [tasks/21-storage.md](tasks/21-storage.md) | 4.14: persistent claim on the default storage class |
| 22 | [tasks/22-statefulset.md](tasks/22-statefulset.md) | 4.14: StatefulSet volume |
| 23 | [tasks/23-scheduling.md](tasks/23-scheduling.md) | 4.14 notes: placement and a toleration |
| 24 | [tasks/24-cluster-inspect.md](tasks/24-cluster-inspect.md) | 4.14: read the version, do not upgrade |
| 25 | [tasks/25-cleanup.md](tasks/25-cleanup.md) | Remove the `e418` objects |

## Grade

```bash
./exam-4.18/verify/check.sh safety
./exam-4.18/verify/check.sh 01
./exam-4.18/verify/check.sh
```

`./exam-4.18/verify/check.sh` grades safety and tasks 01–15 and 17–24. Task 25 is separate. Task 12 checks that the subscription exists and does not wait for the CSV. After the CSV is `Succeeded`, run `./exam-4.18/verify/check.sh 12-installed`. Tasks 01 and 24 pass before you change anything, as long as `cluster.env` still points at this admin context and nobody has started an upgrade or added the `e418.lab/schedule` taint.
