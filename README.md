# EX280 practice lab

Original practice for the published [EX280](https://www.redhat.com/en/services/training/red-hat-certified-openshift-administrator-exam) objectives on OpenShift 4.22. These tasks are not exam items.

The lab targets the sandbox named in [cluster.env](cluster.env):

- context `default/api-ocp-tp6xb-sandbox3523-opentlc-com:6443/admin`
- API `https://api.ocp.tp6xb.sandbox3523.opentlc.com:6443`
- apps domain `apps.ocp.tp6xb.sandbox3523.opentlc.com`
- user `admin`

`verify/check.sh` and the answer keys read those values from [cluster.env](cluster.env). Every `oc` call from those scripts passes `--context` from that file.

## Safety

- Lab projects, users, groups, and the HTPasswd provider use the prefix `ex280`.
- The `rhbk` Keycloak provider stays in the identity provider list, with issuer `https://sso.apps.ocp.tp6xb.sandbox3523.opentlc.com/realms/sso` and client ID `idp-4-ocp`.
- Keycloak, cert-manager, and OpenShift Lightspeed stay installed. The single node stays untainted.
- Non-HTTP access uses a `Service` of type `LoadBalancer`. This cluster is on AWS, so that service gets an AWS load balancer.

Replacing the identity provider list with only the HTPasswd provider removes Keycloak and can lock out `admin`. The answer key reads the live `oauth/cluster` object and appends `ex280-htpasswd`.

When you are finished, task 15 removes the lab objects and keeps `rhbk`:

```bash
EX280_CLEANUP=yes ./solutions/15-cleanup.sh
./verify/check.sh 15
```

`EX280_RESET_IDP=yes ./solutions/reset-lab-idp.sh` removes only the HTPasswd provider.

## Practice

Work as `admin`. Do the tasks in order. Each file states the goal and the end state. After you try a task, `solutions/` has a walkthrough (`01-htpasswd.md` and the rest) and the matching script.

Product docs for this release: https://docs.openshift.com/container-platform/4.22/

Console: https://console-openshift-console.apps.ocp.tp6xb.sandbox3523.opentlc.com

Tools on your workstation: `oc` 4.22, `python3`, `htpasswd` (bcrypt, `htpasswd -B`), `openssl`, and `helm` 3.

## Grade

The grader only reads the cluster. It also runs `oc exec` for the network-policy connectivity check.

```bash
./verify/check.sh safety
./verify/check.sh 01
./verify/check.sh 13-installed
./verify/check.sh
```

`./verify/check.sh` grades safety and tasks 01–14. Task 15 is separate, so a full grade does not fail just because the lab is still installed. Task 13 checks that grafana-operator is gone, so that section also passes before you install it. Use `13-installed` after the CSV is `Succeeded` and before you uninstall it. A failing safety check means `rhbk` or the pre-existing operators moved. Fix that before trusting the other results.

## Tasks

| Task | File | Objective |
| --- | --- | --- |
| 01 | [tasks/01-htpasswd.md](tasks/01-htpasswd.md) | HTPasswd identity provider beside `rhbk` |
| 02 | [tasks/02-users-rbac.md](tasks/02-users-rbac.md) | Users, password change, groups, project RBAC |
| 03 | [tasks/03-self-service.md](tasks/03-self-service.md) | Quotas, limit range, project template |
| 04 | [tasks/04-manifests.md](tasks/04-manifests.md) | Deployment, service, edge route |
| 05 | [tasks/05-secrets-configmaps.md](tasks/05-secrets-configmaps.md) | Secret and config map env and files |
| 06 | [tasks/06-kustomize.md](tasks/06-kustomize.md) | Kustomize overlay |
| 07 | [tasks/07-templates-helm.md](tasks/07-templates-helm.md) | OpenShift template and Helm |
| 08 | [tasks/08-tls-routes.md](tasks/08-tls-routes.md) | TLS route and the default ingress controller |
| 09 | [tasks/09-network-policy.md](tasks/09-network-policy.md) | NetworkPolicy allow and deny |
| 10 | [tasks/10-loadbalancer.md](tasks/10-loadbalancer.md) | LoadBalancer service |
| 11 | [tasks/11-app-security.md](tasks/11-app-security.md) | Service account, SCC `anyuid`, secret |
| 12 | [tasks/12-jobs.md](tasks/12-jobs.md) | Job and CronJob |
| 13 | [tasks/13-operators.md](tasks/13-operators.md) | Install and remove grafana-operator |
| 14 | [tasks/14-observe.md](tasks/14-observe.md) | Repair a broken app and use the console |
| 15 | [tasks/15-cleanup.md](tasks/15-cleanup.md) | Remove lab objects and keep `rhbk` |

Older exam blueprints included persistent storage, probes, image streams, rollbacks, and pod placement. Those drills are in [exam-414/](exam-414/README.md). [exam-414/4.22-differences.md](exam-414/4.22-differences.md) compares the published 4.14, 4.18, and 4.22 objectives.

The 4.18 and 4.22 objective lists match. [exam-4.18/](exam-4.18/README.md) is a practice set for that blueprint, and [exam-4.18/4.18-vs-4.22.md](exam-4.18/4.18-vs-4.22.md) is the 4.18 versus 4.22 note. Tasks 17–24 in that folder repeat the exam-414 drills and are marked as 4.14 material. The `e418` objects are separate from `ex280` and `e414`.
