# EX280 4.14 practice

Start with the repository guide: [README](../README.md). It says which folder matches the version on your exam.

Original drills for the published EX280 4.14 objectives that the 4.22 lab in the parent folder does not cover. These are not exam items, and they are not a copy of the community notes at [DO280-v4.14](https://github.com/anishrana2001/Openshift/tree/main/DO280-v4.14). That folder was used as a topic list. Names, sizes, and projects here are different on purpose.

How 4.14, 4.18, and 4.22 differ: [4.22-differences.md](4.22-differences.md).

Authentication, groups, quotas, routes, secrets, Kustomize, Helm, network policy, operators, service accounts, and cron jobs stay in the parent [tasks](../tasks/01-htpasswd.md). Do those there.

## Safety

Scripts read [cluster.env](../cluster.env) and pass `--context` on every `oc` call. They do not change `oauth/cluster`, Keycloak, cert-manager, or OpenShift Lightspeed.

- Projects and objects use the prefix `e414`.
- Storage uses this sandbox's default class, `gp3-csi` (EBS, ReadWriteOnce).
- Nothing in these scripts taints a node or starts a cluster upgrade.
- `rhbk` stays in the identity provider list.

When you are finished:

```bash
E414_CLEANUP=yes ./exam-4.14/solutions/09-cleanup.sh
./exam-4.14/verify/check.sh 09
```

## Practice

Work as `admin`. Each task states the goal and the end state. After you try it, `solutions/` has the walkthrough and the script.

| Task | File | Objective from the 4.14 blueprint |
| --- | --- | --- |
| 01 | [tasks/01-probes.md](tasks/01-probes.md) | Liveness and readiness probes |
| 02 | [tasks/02-scale-hpa.md](tasks/02-scale-hpa.md) | Requests and scaling |
| 03 | [tasks/03-rollback.md](tasks/03-rollback.md) | Roll back a failed deployment |
| 04 | [tasks/04-imagestream.md](tasks/04-imagestream.md) | Image stream and image-change trigger |
| 05 | [tasks/05-storage.md](tasks/05-storage.md) | Persistent volume claim on the default storage class |
| 06 | [tasks/06-statefulset.md](tasks/06-statefulset.md) | StatefulSet with its own volume |
| 07 | [tasks/07-scheduling.md](tasks/07-scheduling.md) | Place a pod on a worker, with a toleration and no new taint |
| 08 | [tasks/08-cluster-inspect.md](tasks/08-cluster-inspect.md) | Read cluster version and deprecated API use. Do not upgrade |
| 09 | [tasks/09-cleanup.md](tasks/09-cleanup.md) | Remove the `e414` objects |

## Grade

```bash
./exam-4.14/verify/check.sh safety
./exam-4.14/verify/check.sh 01
./exam-4.14/verify/check.sh
```

`./exam-4.14/verify/check.sh` grades safety and tasks 01–08. Task 09 is separate. Task 08 passes while the cluster version is available and no `e414` taint exists, including before you run the inspect commands.
