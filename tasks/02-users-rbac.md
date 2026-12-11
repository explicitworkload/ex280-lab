# 02 — Users, groups, and project RBAC

## Scenario

Turn the HTPasswd accounts into OpenShift users, change one password, and give the shop team access to project `ex280-shop`. Also practice deleting a user.

## Constraints

- Complete task 01 first. Leave provider `ex280-htpasswd` and every other identity provider in place.
- Project: `ex280-shop`.
- Users `ex280-deva`, `ex280-devb`, and `ex280-lead` each have an identity `ex280-htpasswd:<user>`. A successful login creates the user and the identity. Keep the admin kubeconfig on the `admin` context; use a separate kubeconfig for those logins.
- Change `ex280-deva` to `DevA-pass-2`. `DevA-pass-1` must stop matching. `ex280-devb` stays `DevB-pass-1`. `ex280-lead` stays `Lead-pass-1`.
- Update the existing secret and reload the OAuth server so the new file is what login uses.
- Create `ex280-temp` / `Temp-pass-1`, log in once so the user exists, then delete the user and the identity and remove the account from the htpasswd file.
- Group `ex280-developers` contains `ex280-deva` and `ex280-devb` and has `edit` on `ex280-shop`.
- Group `ex280-leads` contains `ex280-lead` and has `admin` on `ex280-shop`.
- These three users stay off `cluster-admin`.
- This lab's accounts stay `ex280-deva`, `ex280-devb`, and `ex280-lead`. The groups stay `ex280-developers` (`edit` on `ex280-shop`) and `ex280-leads` (`admin` on `ex280-shop`). The HTPasswd secret stays the one from task 01.
- A sitting can ask you to delete the kubeadmin user after another account has `cluster-admin` and you have logged in as that account. On this cluster, leave `secret/kubeadmin` in `kube-system`. Deleting it here removes the break-glass login.

## Done when

- The three users and their HTPasswd identities exist. `ex280-temp` and its identity are gone.
- The htpasswd file matches the passwords in the constraints.
- `ex280-devb` can get pods in `ex280-shop` and `ex280-deva` cannot create rolebindings there. `ex280-lead` can create rolebindings in that project.

## Grade

```bash
./verify/check.sh 02
```

Answer key, after you try: [solutions/02-users-rbac.md](../solutions/02-users-rbac.md) and [solutions/02-users-rbac.sh](../solutions/02-users-rbac.sh).
