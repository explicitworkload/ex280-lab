# 02 — Users, groups, and project RBAC

Walkthrough for [02-users-rbac.sh](02-users-rbac.sh). Finish task 01 first. The HTPasswd provider has to already exist.

OpenShift creates the `User` and `Identity` objects the first time a person logs in. Writing the password file does not create those objects by itself.

## 1. Create the shop project

```bash
oc new-project ex280-shop --skip-config-write
```

`--skip-config-write` leaves your kubeconfig pointed at the admin context. Later role bindings need this project to exist.

## 2. Change deva's password and add a temporary user

```bash
htpasswd -c -B -b users.htpasswd ex280-deva 'DevA-pass-2'
htpasswd -B -b users.htpasswd ex280-devb 'DevB-pass-1'
htpasswd -B -b users.htpasswd ex280-lead 'Lead-pass-1'
htpasswd -B -b users.htpasswd ex280-temp 'Temp-pass-1'
oc create secret generic ex280-htpasswd \
  --from-file=htpasswd=users.htpasswd \
  -n openshift-config \
  --dry-run=client -o yaml | oc apply -f -
oc -n openshift-authentication rollout restart deployment/oauth-openshift
oc -n openshift-authentication rollout status deployment/oauth-openshift
```

Rebuilding the file with `-c` replaces the previous hashes. `ex280-deva` moves from `DevA-pass-1` to `DevA-pass-2`. The other two passwords stay the same. `ex280-temp` exists only so you can practice deleting a user.

## 3. Log in as the temporary user, then delete it

Use a separate kubeconfig so `oc login` does not replace the admin context:

```bash
oc login "$API" --kubeconfig=/tmp/ex280-temp.kubeconfig \
  --insecure-skip-tls-verify=true \
  -u ex280-temp -p 'Temp-pass-1'
oc delete user ex280-temp
oc delete identity 'ex280-htpasswd:ex280-temp'
```

A successful login creates `User/ex280-temp` and `Identity/ex280-htpasswd:ex280-temp`. Delete both. Deleting the user leaves the identity behind, and that identity would still map to the username on a later login.

This cluster's kubeconfig uses insecure TLS, so the script copies that setting into the throwaway kubeconfig. If a cluster has a CA bundle instead, pass `--certificate-authority` rather than `--insecure-skip-tls-verify`.

## 4. Remove the temporary account from the password file

```bash
htpasswd -c -B -b users.htpasswd ex280-deva 'DevA-pass-2'
htpasswd -B -b users.htpasswd ex280-devb 'DevB-pass-1'
htpasswd -B -b users.htpasswd ex280-lead 'Lead-pass-1'
oc create secret generic ex280-htpasswd \
  --from-file=htpasswd=users.htpasswd \
  -n openshift-config --dry-run=client -o yaml | oc apply -f -
oc -n openshift-authentication rollout restart deployment/oauth-openshift
```

`htpasswd -D` is the other way to drop one line. Rewriting the three remaining users has the same result. Restart OAuth again so the deleted account cannot authenticate.

## 5. Prove the old password fails, then log in as the three users

```bash
oc login "$API" --kubeconfig=/tmp/deva-old.kubeconfig \
  --insecure-skip-tls-verify=true -u ex280-deva -p 'DevA-pass-1'
```

That login must fail. Then log in once each as `ex280-deva` / `DevA-pass-2`, `ex280-devb` / `DevB-pass-1`, and `ex280-lead` / `Lead-pass-1`. Each success creates the user and the identity `ex280-htpasswd:<username>`.

## 6. Create groups and bind them to the project

```bash
oc adm groups new ex280-developers ex280-deva ex280-devb
oc adm groups new ex280-leads ex280-lead
oc adm policy add-role-to-group edit ex280-developers -n ex280-shop
oc adm policy add-role-to-group admin ex280-leads -n ex280-shop
```

`edit` lets the developers change workloads. It does not let them create role bindings. `admin` on the project lets the lead manage membership and bindings inside `ex280-shop`. These are project role bindings, so none of these users become `cluster-admin`.

If a group already exists, `oc adm groups new` fails. The script uses `oc adm groups add-users` in that case.

A real login as `ex280-devb` can get pods. This check does not:

```bash
oc auth can-i get pods -n ex280-shop --as=ex280-devb
```

Impersonation does not load OpenShift groups, so that command answers `no` even when the `edit` binding is correct. Pass the group the same way the login token does:

```bash
oc auth can-i get pods -n ex280-shop --as=ex280-devb --as-group=ex280-developers
```

## Check

```bash
oc get users,identities,groups
oc get rolebinding -n ex280-shop
./verify/check.sh 02
```
