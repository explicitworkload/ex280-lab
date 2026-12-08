# 01 — HTPasswd identity provider

Walkthrough for [01-htpasswd.sh](01-htpasswd.sh). The script pins the context from `cluster.env`. The commands below are the same steps.

This adds a second login method for the shop accounts. `admin` keeps signing in through the existing `rhbk` Keycloak provider.

## 1. Build a bcrypt password file

```bash
htpasswd -c -B -b users.htpasswd ex280-deva 'DevA-pass-1'
htpasswd -B -b users.htpasswd ex280-devb 'DevB-pass-1'
htpasswd -B -b users.htpasswd ex280-lead 'Lead-pass-1'
```

`-c` creates the file and must be used only on the first user. `-B` selects bcrypt (`$2y$`), which OpenShift accepts for an HTPasswd provider. `-b` reads the password from the argument list so the command does not prompt.

## 2. Store the file in openshift-config

```bash
oc create secret generic ex280-htpasswd \
  --from-file=htpasswd=users.htpasswd \
  -n openshift-config \
  --dry-run=client -o yaml | oc apply -f -
```

The secret key has to be exactly `htpasswd`. `--from-file=htpasswd=...` sets that key from the filename on the left. The secret lives in `openshift-config` because the OAuth server reads identity provider files from that namespace. `--dry-run=client | oc apply` creates the secret the first time and updates it when you run the command again.

## 3. Append the provider to the live OAuth list

```bash
oc get oauth cluster -o json > /tmp/oauth.json
```

Read the current `identityProviders` array, keep every existing entry (including the full `rhbk` object, with its issuer, client ID, and client secret reference), and append:

```yaml
- name: ex280-htpasswd
  mappingMethod: claim
  type: HTPasswd
  htpasswd:
    fileData:
      name: ex280-htpasswd
```

Then send the whole list back:

```bash
oc patch oauth cluster --type=merge --patch-file /tmp/oauth-patch.json
```

A merge patch replaces the entire `identityProviders` array. The patch therefore has to include the `rhbk` object you just read. `mappingMethod: claim` means a successful login creates the OpenShift user and identity from the username in the file.

The script stops if `rhbk` is missing before it writes the patch.

## 4. Reload the OAuth server

```bash
oc -n openshift-authentication rollout restart deployment/oauth-openshift
oc -n openshift-authentication rollout status deployment/oauth-openshift --timeout=300s
```

The OAuth deployment mounts the HTPasswd secret. Restarting it loads the new file. Console login pauses until the new pod is ready, then both `rhbk` and `ex280-htpasswd` are available.

## Check

```bash
oc get oauth cluster -o jsonpath='{range .spec.identityProviders[*]}{.name}{" "}{.type}{"\n"}{end}'
./verify/check.sh 01
```

The list should show `rhbk` and `ex280-htpasswd`.
