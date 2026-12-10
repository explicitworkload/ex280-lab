# 02 — HTPasswd identity provider

Walkthrough for [02-htpasswd.sh](02-htpasswd.sh). The script pins the context from `cluster.env`. The commands below are the same steps.

This adds `e418-htpasswd` beside the providers already on the cluster. `rhbk` stays. If `ex280-htpasswd` is already in the list, it stays too.

## 1. Build a bcrypt password file

```bash
htpasswd -c -B -b users.htpasswd e418-ops 'Ops-pass-1'
htpasswd -B -b users.htpasswd e418-builder 'Build-pass-1'
htpasswd -B -b users.htpasswd e418-guest 'Guest-pass-1'
```

`-c` creates the file and is only for the first user. `-B` selects bcrypt. `-b` takes the password on the command line.

## 2. Store the file in openshift-config

```bash
oc create secret generic e418-htpasswd \
  --from-file=htpasswd=users.htpasswd \
  -n openshift-config \
  --dry-run=client -o yaml | oc apply -f -
```

The secret key has to be exactly `htpasswd`. The OAuth server reads identity provider files from `openshift-config`.

## 3. Append the provider to the live OAuth list

```bash
oc get oauth cluster -o json > /tmp/oauth.json
```

Read the current `identityProviders` array, keep every existing entry (including the full `rhbk` object, with its issuer, client ID, and client secret reference), and append:

```yaml
- name: e418-htpasswd
  mappingMethod: claim
  type: HTPasswd
  htpasswd:
    fileData:
      name: e418-htpasswd
```

Then send the whole list back:

```bash
oc patch oauth cluster --type=merge --patch-file /tmp/oauth-patch.json
```

A merge patch replaces the entire `identityProviders` array. The patch has to include `rhbk`, and `ex280-htpasswd` if that provider is already there. Writing a file that contains only `e418-htpasswd` removes Keycloak. `mappingMethod: claim` means a successful login creates the user and the identity from the username in the file.

The script stops if `rhbk` is missing before it writes the patch.

## 4. Reload the OAuth server

```bash
oc -n openshift-authentication rollout restart deployment/oauth-openshift
oc -n openshift-authentication rollout status deployment/oauth-openshift --timeout=300s
```

The OAuth deployment mounts the HTPasswd secret. Restarting it loads the new file. Console login pauses until the new pod is ready. After that, log in once as each user with a separate kubeconfig so the admin context stays put. Each login creates `User` and `Identity/e418-htpasswd:<user>`.

## Check

```bash
oc get oauth cluster -o jsonpath='{range .spec.identityProviders[*]}{.name}{" "}{.type}{"\n"}{end}'
./exam-4.18/verify/check.sh 02
```

The list should still show `rhbk`, and it should now show `e418-htpasswd`.
