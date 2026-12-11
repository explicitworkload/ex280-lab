# Red Hat Certified OpenShift Container Platform (EX280) 4.22 / 4.18 / 4.14 practice

Practice materials for the [Red Hat Certified OpenShift Administrator exam (EX280)](https://www.redhat.com/en/services/training/red-hat-certified-openshift-administrator-exam).

These tasks follow the official objectives Red Hat published in 2026. The objective codes in that publication are `EX280V414K`, `EX280V418K`, and `EX280V422K`. Read them in [Certification Exam Objectives by Version](https://training-lms.redhat.com/public_content/redhat/training/Red%20Hat%20Certification%20Exam%20Objectives%20by%20Version.pdf).

Before you start, open your Red Hat account and read the OpenShift version on the EX280 exam assigned to you. Practice that version. The console, the docs, and the command output follow the product release even when two objective lists name the same skills.

The tasks are original practice mapped to those objectives. They are not exam items.

## Contents

- [What the exam asks of you](#what-the-exam-asks-of-you)
- [Which folder matches your exam](#which-folder-matches-your-exam)
- [How to run a task](#how-to-run-a-task)
- [Keep the three labs apart](#keep-the-three-labs-apart)
- [Repository map](#repository-map)
- [4.22 tasks](#422-tasks)

## What the exam asks of you

EX280 is a performance exam. You get a live cluster and about 3 hours, and the work you do has to still be there and working when you finish. Each task is a goal on that cluster. You look up the docs, make the change, and check that it holds.

Practice the same way. Use a cluster that stays up for the whole session: the lab cluster from the DO280 course, or an OpenShift cluster you install yourself. Later tasks in each set depend on objects from earlier tasks, so the cluster has to keep those objects. A cluster that wipes itself between exercises will not carry a full run.

## Which folder matches your exam

4.14, 4.18, and 4.22 are all in this repository as references. Pick the set that matches the version in your Red Hat account.

| Version on your exam | Start here | What that set is |
| --- | --- | --- |
| 4.22 | [tasks/](tasks/01-htpasswd.md) | The current objective list. This is the lab in the root of the repository. |
| 4.18 | [exam-4.18/](exam-4.18/README.md) tasks 01–15 | The same published skills as 4.22, with its own `e418` object names. |
| 4.14 | [tasks/](tasks/01-htpasswd.md) and [exam-4.14/](exam-4.14/README.md) | Skills that stayed on later exams, plus the 4.14 objectives that 4.18 and 4.22 dropped. |

`EX280V418K` and `EX280V422K` describe the same skills. 4.22 is a newer OpenShift release, so use the docs for the release you are actually logged into. [exam-4.18/4.18-vs-4.22.md](exam-4.18/4.18-vs-4.22.md) is that comparison. [exam-4.14/4.22-differences.md](exam-4.14/4.22-differences.md) is the comparison from the 4.14 blueprint forward.

Tasks 17–24 in `exam-4.18/` repeat the `exam-4.14/` drills and are marked as 4.14 material. That folder has no task 16: cleanup moved to task 25 so the added drills could keep the numbers 17–24.

Product docs:

- 4.14: https://docs.redhat.com/en/documentation/openshift_container_platform/4.14
- 4.18: https://docs.redhat.com/en/documentation/openshift_container_platform/4.18
- 4.22: https://docs.openshift.com/container-platform/4.22/

## How to run a task

1. Copy [cluster.env.sample](cluster.env.sample) to `cluster.env` and point it at the cluster you will keep for the session. Every grader and answer-key script reads `cluster.env` and passes `--context` on every `oc` call. `cluster.env` stays on your machine.
2. Open one task file. It states the goal and the end state.
3. Do the work on the cluster. Use the docs for your version, `oc explain`, and `oc <command> -h`.
4. Grade that one task.
5. Open the matching file under `solutions/` after you have tried it. Each walkthrough explains the steps. The shell script beside it is the same procedure.

Set `CLUSTER_CONTEXT`, `API`, and `APPS_DOMAIN` to your cluster. `CLUSTER_CONTEXT` has to be a context name that `oc config get-contexts` already lists. Most clusters have no `rhbk` provider, and the graders do not look for one. The exception is task 01: if `admin` signs in through `rhbk`, set `PRESERVE_IDP=rhbk` so that task appends HTPasswd without removing `rhbk`. Leave `PRESERVE_IDP` empty when you do not use that provider. Replacing the identity provider list with only HTPasswd logs out the account you are using.

If a task tells you to remove the kubeadmin user, first confirm that another account has `cluster-admin` and that you can log in as that account. Otherwise you lose access to the cluster for the rest of the exam.

Confirm the context before the first task:

```bash
oc config get-contexts
oc --context "$(grep ^CLUSTER_CONTEXT= cluster.env | cut -d= -f2-)" whoami
oc --context "$(grep ^CLUSTER_CONTEXT= cluster.env | cut -d= -f2-)" get oauth cluster
```

Parent-lab solution scripts expect `whoami` to be `admin` or `kubeadmin`.

Tools on the workstation: `oc` close to the cluster version, `python3`, `htpasswd` with bcrypt (`htpasswd -B`), `openssl`, and `helm` 3. Run the shell scripts with `bash`.

Grade from the repository root:

```bash
./verify/check.sh safety
./verify/check.sh 01
./verify/check.sh
```

`./verify/check.sh` grades safety and tasks 01–14. Task 15 is separate, so a full grade still passes while the lab is installed, except task 13: that check passes only after the File Integrity Operator CSV is `Succeeded` and `openshift-file-integrity` is labeled for cluster monitoring. A failing safety check means the context in `cluster.env` is not logged in as `admin` or `kubeadmin`. Fix that before you trust the other results.

The other two sets use the same pattern:

```bash
./exam-4.18/verify/check.sh safety
./exam-4.18/verify/check.sh 01
./exam-4.18/verify/check.sh

./exam-4.14/verify/check.sh safety
./exam-4.14/verify/check.sh 01
./exam-4.14/verify/check.sh
```

`exam-4.18` full grade covers tasks 01–15 and 17–24. After the grafana CSV is `Succeeded`, run `./exam-4.18/verify/check.sh 12-installed`. `exam-4.14` full grade covers tasks 01–08.

## Keep the three labs apart

Each set uses its own prefix. You can leave all three installed on one cluster. Cleanup deletes only that prefix, and only when you set the variable.

| Prefix | Folder | When you are finished |
| --- | --- | --- |
| `ex280` | `tasks/` | `EX280_CLEANUP=yes ./solutions/15-cleanup.sh` then `./verify/check.sh 15` |
| `e418` | `exam-4.18/` | `E418_CLEANUP=yes ./exam-4.18/solutions/25-cleanup.sh` then `./exam-4.18/verify/check.sh 25` |
| `e414` | `exam-4.14/` | `E414_CLEANUP=yes ./exam-4.14/solutions/09-cleanup.sh` then `./exam-4.14/verify/check.sh 09` |

`EX280_RESET_IDP=yes ./solutions/reset-lab-idp.sh` removes only the parent lab's HTPasswd provider.

On a shared cluster, leave these alone:

- The identity provider you use to log in. Task 01 reads the live list and appends HTPasswd. When that provider is `rhbk`, set `PRESERVE_IDP=rhbk`.
- `kubeadmin`, until another `cluster-admin` account can log in.
- The `system:authenticated:oauth` group on the self-provisioner binding. Removing it stops project creation for everyone else.
- Node taints, drains, machine-config pauses, and cluster upgrades.
- MetalLB and Multus. On 4.18 and 4.22, non-HTTP exposure is a `Service` of type `LoadBalancer`.
- Operators you did not install for this lab, including cert-manager or OpenShift Lightspeed when those are already present.

## Repository map

| Path | What it is |
| --- | --- |
| [README.md](README.md) | This guide. Start here. |
| [cluster.env.sample](cluster.env.sample) | Template for `cluster.env`. Copy it and fill in your cluster. `cluster.env` is not committed. |
| [tasks/](tasks/01-htpasswd.md) | 4.22 prompts, tasks 01–15. |
| [solutions/](solutions/README.md) | Walkthroughs and scripts for `tasks/`. |
| [verify/](verify/check.sh) | Read-only grader for `tasks/`. |
| [lib/common.sh](lib/common.sh) | Helpers sourced by the parent solution scripts. |
| [tasks/setup/](tasks/setup/14-broken-app.sh) | Seeds the broken application for task 14. |
| [exam-4.18/](exam-4.18/README.md) | 4.18 practice set. Tasks 17–24 are the 4.14 drills. |
| [exam-4.14/](exam-4.14/README.md) | 4.14 objectives that the root lab does not cover. |

## 4.22 tasks

Work these in order when your exam is 4.22. The same skills, under `e418` names, are tasks 01–15 in [exam-4.18/](exam-4.18/README.md).

| Task | File | Objective |
| --- | --- | --- |
| 01 | [tasks/01-htpasswd.md](tasks/01-htpasswd.md) | HTPasswd identity provider beside the logins already on the cluster |
| 02 | [tasks/02-users-rbac.md](tasks/02-users-rbac.md) | Users, password change, groups, project RBAC |
| 03 | [tasks/03-self-service.md](tasks/03-self-service.md) | Quotas, limit range, project template with a limit range |
| 04 | [tasks/04-manifests.md](tasks/04-manifests.md) | Deployment, service, edge route |
| 05 | [tasks/05-secrets-configmaps.md](tasks/05-secrets-configmaps.md) | Secret and config map env and files |
| 06 | [tasks/06-kustomize.md](tasks/06-kustomize.md) | Kustomize overlay |
| 07 | [tasks/07-templates-helm.md](tasks/07-templates-helm.md) | OpenShift template and Helm |
| 08 | [tasks/08-tls-routes.md](tasks/08-tls-routes.md) | Edge route using the provided certificate files |
| 09 | [tasks/09-network-policy.md](tasks/09-network-policy.md) | NetworkPolicy across two projects |
| 10 | [tasks/10-loadbalancer.md](tasks/10-loadbalancer.md) | LoadBalancer service |
| 11 | [tasks/11-app-security.md](tasks/11-app-security.md) | Service account, SCC `anyuid`, secret |
| 12 | [tasks/12-jobs.md](tasks/12-jobs.md) | CronJob every minute |
| 13 | [tasks/13-operators.md](tasks/13-operators.md) | File Integrity Operator and cluster monitoring |
| 14 | [tasks/14-observe.md](tasks/14-observe.md) | Repair broken apps and use the console |
| 15 | [tasks/15-cleanup.md](tasks/15-cleanup.md) | Remove `ex280` objects and leave every other login in place |
