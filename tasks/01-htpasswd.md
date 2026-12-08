# 01 — HTPasswd identity provider

## Scenario

The sandbox already signs `admin` in through Keycloak (`rhbk`). The shop team also needs local accounts. Add an HTPasswd provider without changing the Keycloak provider.

## Constraints

- Use the admin context in `cluster.env`.
- Provider name: `ex280-htpasswd`. Type: `HTPasswd`. Mapping method: `claim`.
- Password file: secret `ex280-htpasswd` in `openshift-config`, key `htpasswd`. The provider's `fileData.name` is that secret.
- Hash the passwords with bcrypt (`htpasswd -B`).
- Seed these accounts:
  - `ex280-deva` / `DevA-pass-1`
  - `ex280-devb` / `DevB-pass-1`
  - `ex280-lead` / `Lead-pass-1`
- `rhbk` stays in the identity provider list with its current OpenID issuer and client ID. Build the updated list from the live `oauth/cluster` object and append the new provider.

## Done when

- `oauth/cluster` lists `rhbk` and `ex280-htpasswd`.
- `ex280-htpasswd` is HTPasswd, mapping `claim`, and references secret `ex280-htpasswd`.
- The secret decodes to a bcrypt htpasswd file for the three accounts and the passwords above.
- User `admin` still has an identity that starts with `rhbk:`.

## Grade

```bash
./verify/check.sh 01
```

Answer key, after you try: [solutions/01-htpasswd.md](../solutions/01-htpasswd.md) and [solutions/01-htpasswd.sh](../solutions/01-htpasswd.sh).
