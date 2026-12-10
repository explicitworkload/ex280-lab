# 02 — HTPasswd identity provider

## Scenario

Add an HTPasswd provider beside the providers that are already on the cluster. Create three accounts and log in once each so the user and the identity exist.

## Constraints

- Provider name `e418-htpasswd`, type `HTPasswd`, mapping method `claim`.
- Secret `e418-htpasswd` in `openshift-config`, key `htpasswd`.
- Users and passwords: `e418-ops` / `Ops-pass-1`, `e418-builder` / `Build-pass-1`, `e418-guest` / `Guest-pass-1`. Bcrypt hashes.
- Identities `e418-htpasswd:<user>`.
- Keep every provider already on the cluster. If `admin` signs in through `rhbk`, that entry stays; set `PRESERVE_IDP=rhbk` so the grader checks it. If `ex280-htpasswd` is already in the list, keep that too. Do not replace the identity provider array with only the new provider.
- Log in with a throwaway kubeconfig so the admin context stays put. Restart the OAuth server so it reads the new file.

## Done when

- The provider and the secret exist, the three passwords match, and each user has an identity. Every provider that was already on the cluster is still there.

## Grade

```bash
./exam-4.18/verify/check.sh 02
```

Answer key, after you try: [solutions/02-htpasswd.md](../solutions/02-htpasswd.md) and [solutions/02-htpasswd.sh](../solutions/02-htpasswd.sh).
