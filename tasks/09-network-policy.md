# 09 — Network policy

## Scenario

The database runs in its own project. Only a labeled client in a second project may open it. A second client in that project is denied. OVN-Kubernetes enforces the policy.

## Constraints

- Namespace `ex280-db`. Deployment `ex280-db`, label `app=ex280-db`, image `quay.io/openshift/origin-hello-openshift:latest`, container port `8080`, task 04 resource sizes.
- Service `ex280-db` in that namespace, port `8080`, target port `8080`, selector `app=ex280-db`.
- Namespace `ex280-check`, labeled `ex280.lab/network=clients`.
- Deployment `ex280-client-allow` in `ex280-check`, labels `app=ex280-client` and `access=allow`.
- Deployment `ex280-client-deny` in `ex280-check`, labels `app=ex280-client` and `access=deny`.
- Both clients use image `registry.access.redhat.com/ubi9/ubi:latest` and command `/bin/sleep infinity`, with the same resource sizes.
- `NetworkPolicy` `ex280-db-allow` in `ex280-db` selects pods `app=ex280-db`, policy type `Ingress`, and allows TCP `8080`.
- The allow rule is one `from` entry that contains both a `namespaceSelector` for `ex280.lab/network=clients` and a `podSelector` for `access=allow`. Selectors in the same `from` entry are combined. A second `from` entry would allow either match on its own.

## Done when

- The database and both clients are available.
- From the allow client, TCP `8080` to `ex280-db.ex280-db.svc` succeeds.
- From the deny client, that connection fails.

The grader checks with:

```bash
oc exec -n ex280-check deploy/ex280-client-allow -- \
  /bin/bash -c "timeout 5 /bin/bash -c 'echo >/dev/tcp/ex280-db.ex280-db.svc/8080'"
```

## Grade

```bash
./verify/check.sh 09
```

Answer key, after you try: [solutions/09-network-policy.md](../solutions/09-network-policy.md) and [solutions/09-network-policy.sh](../solutions/09-network-policy.sh).
