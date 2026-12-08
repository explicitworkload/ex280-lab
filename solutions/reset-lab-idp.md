# Reset the lab identity provider only

Walkthrough for [reset-lab-idp.sh](reset-lab-idp.sh).

Use this when you want the HTPasswd login removed and you want every project, user, and workload left in place. Task 15 is the full cleanup.

```bash
EX280_RESET_IDP=yes ./solutions/reset-lab-idp.sh
```

The script exits unless that variable is `yes`.

## Steps

1. Confirm the current context from `cluster.env` is `admin`.
2. Read `oauth/cluster` and refuse to continue when provider `rhbk` is missing.
3. Build a merge patch whose `identityProviders` list is the live list with `ex280-htpasswd` removed. The `rhbk` entry is copied unchanged, including its issuer, client ID, and client secret reference.
4. `oc patch oauth cluster --type=merge` writes that list.
5. Restart `deployment/oauth-openshift` in `openshift-authentication` and wait for the rollout so the pod drops the HTPasswd file.

Secret `ex280-htpasswd` in `openshift-config` is left in place. Task 15 deletes it. Users, identities, and groups that were created from the HTPasswd logins are also left in place. They can no longer log in through that provider, and their `User` objects still exist until you delete them.

## Check

```bash
oc get oauth cluster -o jsonpath='{range .spec.identityProviders[*]}{.name}{" "}{.type}{"\n"}{end}'
```

The list should contain `rhbk` and should not contain `ex280-htpasswd`.
