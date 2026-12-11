# 15 — Clean up the lab

Walkthrough for [15-cleanup.sh](15-cleanup.sh).

```bash
EX280_CLEANUP=yes ./solutions/15-cleanup.sh
```

The script exits immediately unless that variable is `yes`. Every `oc` call uses the context in `cluster.env`.

## 1. Remember whether OAuth has to reload

The script records whether provider `ex280-htpasswd` and secret `ex280-htpasswd` exist. It restarts `oauth-openshift` only when one of them was present, so a second run does not bounce login for no reason.

## 2. Remove the operator, the Helm release, and the namespaces

If `openshift-file-integrity` exists because this lab installed it, delete the `file-integrity-operator` Subscription, then its CSV, then its OperatorGroup, then the namespace. Deleting the Subscription first stops OLM from recreating the CSV. Skip that namespace when the operator was already installed for another reason.

If Helm is installed and `ex280-helm` exists, `helm uninstall ex280-web -n ex280-helm` removes the release. Deleting the namespace would remove the release secret too. Uninstalling first is the clean Helm path.

Then delete every namespace whose name starts with `ex280-` and wait until each is gone. That list includes `ex280-shop`, `ex280-db`, `ex280-check`, `ex280-tcp`, `ex280-secure`, `ex280-jobs`, and `ex280-fix`. Deleting `ex280-tcp` deletes the LoadBalancer Service, and the AWS cloud controller deletes the load balancer.

## 3. Delete cluster objects and identities

In this order:

- `ClusterResourceQuota`, `ClusterRoleBinding`, and `ClusterRole` objects named `ex280-*`
- groups named `ex280-*`
- identities named `ex280-*`, including `ex280-htpasswd:ex280-deva`
- users named `ex280-*`

Identities are deleted as well as users. A leftover identity would still point at the username if the HTPasswd provider were added again.

If `project.config.openshift.io/cluster` references template `ex280-project-request`, the script removes `spec.projectRequestTemplate` and deletes that template from `openshift-config`. New projects then use the built-in template again. The pointer is cleared only when it still names the lab template.

## 4. Drop lab subjects from other cluster role bindings

Some bindings are not named `ex280-*` but still mention the lab. The `anyuid` grant adds subject `system:serviceaccount:ex280-secure:ex280-worker`. Creating `ex280-shop` makes OpenShift Pipelines add subject `pipeline` in namespace `ex280-shop` on `openshift-pipelines-clusterinterceptors`.

The script lists every ClusterRoleBinding and removes subjects whose name starts with `ex280-` or `system:serviceaccount:ex280-`, or whose namespace starts with `ex280-`. Other subjects on those bindings stay.

## 5. Remove the HTPasswd provider last

```bash
oc delete secret ex280-htpasswd -n openshift-config
```

Then read `oauth/cluster`, drop only the provider named `ex280-htpasswd`, and merge-patch the list back. Every other provider is copied unchanged. The patch is refused only when `PRESERVE_IDP` names a provider that is already on the cluster and the new list would drop it.

If the provider or the secret existed at the start, restart `deployment/oauth-openshift` and wait for the rollout.

## 6. What stays

User `admin` and every identity provider other than `ex280-htpasswd` stay. cert-manager and Lightspeed stay when they were already installed. CRDs stay, including the File Integrity Operator CRDs.

## Check

```bash
oc get oauth cluster -o jsonpath='{range .spec.identityProviders[*]}{.name}{" "}{.type}{"\n"}{end}'
./verify/check.sh 15
```

`./verify/check.sh` without a task number does not grade task 15, so a cluster that still has the lab is not failed by the full run.
