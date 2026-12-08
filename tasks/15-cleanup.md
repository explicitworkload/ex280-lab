# 15 — Clean up the lab

## Scenario

The practice window is over. Remove everything this lab added and leave the platform login and the operators that were already installed.

## Constraints

- Use the admin context in `cluster.env`.
- `rhbk` stays in the identity provider list with its current issuer and client ID. Remove `ex280-htpasswd` from that list by editing the live list. Leave every other provider as it is.
- Delete secret `ex280-htpasswd` from `openshift-config`.
- Delete users, identities, and groups whose names start with `ex280-`. That includes `ex280-deva`, `ex280-devb`, `ex280-lead`, `ex280-temp`, `ex280-developers`, and `ex280-leads`.
- Delete every namespace whose name starts with `ex280-`, including `ex280-shop`, `ex280-helm`, `ex280-net`, `ex280-tcp`, `ex280-secure`, `ex280-jobs`, `ex280-operators`, and `ex280-fix`. Deleting `ex280-tcp` also deletes its LoadBalancer service.
- Delete `ClusterResourceQuota` objects whose names start with `ex280-`.
- If `project.config.openshift.io/cluster` points at template `ex280-project-request`, clear that pointer and delete the template from `openshift-config`.
- Remove cluster role binding subjects for `ex280-` users and for service accounts in `ex280-` namespaces. That includes the `anyuid` grant for `system:serviceaccount:ex280-secure:ex280-worker`, and the OpenShift Pipelines subject `pipeline` in `ex280-shop`.
- If subscription `grafana-operator` is still installed, delete the subscription, its CSV, and its operator group. Leave CRDs alone. The Loki CRDs under `loki.grafana.com` belong to the cluster, not this lab.
- Keycloak, cert-manager, and OpenShift Lightspeed stay installed. User `admin` stays.

## Done when

- `./verify/check.sh 15` passes.
- `oc get oauth cluster` still lists `rhbk` and no longer lists `ex280-htpasswd`.

## Grade

```bash
EX280_CLEANUP=yes ./solutions/15-cleanup.sh
./verify/check.sh 15
```

Answer key: [solutions/15-cleanup.md](../solutions/15-cleanup.md) and [solutions/15-cleanup.sh](../solutions/15-cleanup.sh). The script refuses to change the cluster unless `EX280_CLEANUP=yes` is set, and it refuses to patch OAuth when `rhbk` is missing.
