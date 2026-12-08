# 11 — Service account, SCC, and API access

Walkthrough for [11-app-security.sh](11-app-security.sh) and [11-worker.yaml](11-worker.yaml).

The worker pod gets a service account that can read pods in its own project and can run as uid 1000. It does not get permission to delete pods, read secrets through the API, or administer the cluster. The shop users do not receive `anyuid`.

## 1. Service account, role, and binding

```bash
oc create namespace ex280-secure
oc -n ex280-secure create serviceaccount ex280-worker
oc -n ex280-secure create role ex280-pod-reader --verb=get --verb=list --resource=pods
oc -n ex280-secure create rolebinding ex280-pod-reader \
  --role=ex280-pod-reader \
  --serviceaccount=ex280-secure:ex280-worker
```

The role's only rule is `get` and `list` on core `pods`. A `Role` and `RoleBinding` apply inside `ex280-secure` only. `--serviceaccount=ex280-secure:ex280-worker` is the namespace and name of the account that receives the role.

The script pipes `oc create --dry-run=client -o yaml` into `oc apply` so the commands can be run more than once.

## 2. Secret mounted into the pod

```bash
oc -n ex280-secure create secret generic ex280-app-secret \
  --from-literal=TOKEN=ex280-lab-token
```

The Deployment mounts that secret at `/var/run/ex280`. The kubelet mounts secret volumes. The service account does not need `get secrets` for that mount, and the role deliberately withholds it.

## 3. Grant anyuid to that service account

```bash
oc adm policy add-scc-to-user anyuid -z ex280-worker -n ex280-secure
```

The restricted SCC assigns a high uid and rejects `runAsUser: 1000`. `anyuid` allows the pod spec to choose uid 1000. `-z` names a service account, and `-n` is its namespace. The grant is stored as a subject on the `anyuid` cluster role binding:

`system:serviceaccount:ex280-secure:ex280-worker`

The script checks `oc auth can-i` first so a second run does not add the subject again. `ex280-deva`, `ex280-devb`, and `ex280-lead` are not added.

## 4. Run the pod as uid 1000

[11-worker.yaml](11-worker.yaml) sets:

- `serviceAccountName: ex280-worker`
- `automountServiceAccountToken: true`, so the pod can call the API as that account
- `securityContext.runAsUser: 1000`
- the secret volume at `/var/run/ex280`

```bash
oc apply -f solutions/11-worker.yaml
oc -n ex280-secure rollout status deployment/ex280-worker
```

If the SCC grant is missing, the pod stays pending because uid 1000 is not allowed.

## 5. Confirm the API rights

```bash
SA=system:serviceaccount:ex280-secure:ex280-worker
oc auth can-i get pods -n ex280-secure --as="$SA"       # yes
oc auth can-i delete pods -n ex280-secure --as="$SA"    # no
oc auth can-i get secrets -n ex280-secure --as="$SA"    # no
oc auth can-i use securitycontextconstraints/anyuid --as="$SA"  # yes
```

## Check

```bash
./verify/check.sh 11
```
