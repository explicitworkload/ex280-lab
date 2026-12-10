# 01 — HTPasswd identity provider

## Scenario

The shop team needs local accounts. Add an HTPasswd provider by appending it to the providers already on the cluster.

If `admin` signs in through the `rhbk` OpenID provider, that provider stays, including its issuer and client ID. Set `PRESERVE_IDP=rhbk` in `cluster.env` so this task's grader checks that. A cluster without `rhbk` leaves `PRESERVE_IDP` empty. Replacing the identity provider list with only the new provider logs out the account you are using.

If a later task tells you to remove the kubeadmin user, first confirm that another account has `cluster-admin` and that you can log in as that account. Otherwise you lose access to the cluster for the rest of the exam.

## Constraints

- Use the admin context in `cluster.env`.
- Provider name: `ex280-htpasswd`. Type: `HTPasswd`. Mapping method: `claim`.
- Password file: secret `ex280-htpasswd` in `openshift-config`, key `htpasswd`. The provider's `fileData.name` is that secret.
- Hash the passwords with bcrypt (`htpasswd -B`).
- Seed these accounts:
  - `ex280-deva` / `DevA-pass-1`
  - `ex280-devb` / `DevB-pass-1`
  - `ex280-lead` / `Lead-pass-1`
- Build the updated list from the live `oauth/cluster` object and append the new provider. Leave every provider that is already there, including `rhbk` when that is how `admin` logs in.

## Done when

- `oauth/cluster` lists `ex280-htpasswd` and still lists every provider that was already there.
- `ex280-htpasswd` is HTPasswd, mapping `claim`, and references secret `ex280-htpasswd`.
- The secret decodes to a bcrypt htpasswd file for the three accounts and the passwords above.
- When `PRESERVE_IDP` is set, that provider is unchanged and `admin` still has an identity for it.

## Grade

```bash
./verify/check.sh 01
```

Answer key, after you try: [solutions/01-htpasswd.md](../solutions/01-htpasswd.md) and [solutions/01-htpasswd.sh](../solutions/01-htpasswd.sh).
