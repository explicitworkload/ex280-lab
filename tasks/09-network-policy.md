# 09 — Network policy

## Scenario

In project `ex280-net`, only the client labeled `access=allow` may open the API. The other client is denied. OVNKubernetes enforces the policy.

## Constraints

- Deployment `ex280-api`, label `app=ex280-api`, image `quay.io/openshift/origin-hello-openshift:latest`, port `8080`, task 04 resource sizes.
- Service `ex280-api`, port `8080`, selector `app=ex280-api`.
- Deployment `ex280-client-allow`, labels `app=ex280-client` and `access=allow`.
- Deployment `ex280-client-deny`, labels `app=ex280-client` and `access=deny`.
- Both clients use image `registry.access.redhat.com/ubi9/ubi:latest` and command `/bin/sleep infinity`, with the same resource sizes.
- `NetworkPolicy` `ex280-api-allow` selects `app=ex280-api`, policy type `Ingress`, and allows TCP `8080` from pods labeled `access=allow`.

## Done when

- All three deployments are available.
- From the allow client, TCP `8080` to `ex280-api` succeeds.
- From the deny client, that connection fails.

The grader checks with:

```bash
oc exec -n ex280-net deploy/ex280-client-allow -- \
  /bin/bash -c "timeout 5 /bin/bash -c 'echo >/dev/tcp/ex280-api/8080'"
```

## Grade

```bash
./verify/check.sh 09
```

Answer key, after you try: [solutions/09-network-policy.md](../solutions/09-network-policy.md) and [solutions/09-network-policy.sh](../solutions/09-network-policy.sh).
