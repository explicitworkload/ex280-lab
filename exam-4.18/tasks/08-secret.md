# 08 — Secret used by a deployment

## Scenario

Store a database password in a secret and pass that key into the hello container as an environment variable.

## Constraints

- Secret `e418-db` in `e418-app`. Key `DB_PASSWORD`, value `e418-db-pass`.
- Deployment `e418-hello`, container name `hello`, gets environment variable `DB_PASSWORD` from that key. Do not put the password in the deployment as a literal.
- Image `quay.io/openshift/origin-hello-openshift:latest`, port `8080`, label `app=e418-hello`, requests `50m` / `64Mi`, limits `200m` / `256Mi`.

## Done when

- The secret value matches and the container env references the secret key.

## Grade

```bash
./exam-4.18/verify/check.sh 08
```

Answer key, after you try: [solutions/08-secret.md](../solutions/08-secret.md) and [solutions/08-secret.sh](../solutions/08-secret.sh).
