# 11 — Cross-namespace network policy

## Scenario

Publish an API in `e418-api`. Allow TCP 8080 only from pods labeled `access=allow` that also run in a namespace labeled `e418.lab/net=client`. A second client in that same namespace is denied.

## Constraints

- Namespace `e418-api`. Deployment `e418-api`, label `app=e418-api`, image `quay.io/openshift/origin-hello-openshift:latest`, port `8080`, requests `50m` / `64Mi`, limits `200m` / `256Mi`.
- Service `e418-api`, port `8080`, selector `app=e418-api`.
- Namespace `e418-client` labeled `e418.lab/net=client`.
- Deployment `e418-client-allow`, labels `app=e418-client` and `access=allow`.
- Deployment `e418-client-deny`, labels `app=e418-client` and `access=deny`.
- Both clients use `registry.access.redhat.com/ubi9/ubi:latest` and command `/bin/sleep infinity`, with the same resource sizes.
- NetworkPolicy `e418-api-allow` in `e418-api` selects `app=e418-api`, policy type `Ingress`, and allows TCP `8080` only when the namespace selector and the pod selector match together.

OVNKubernetes denies other ingress to those API pods once a policy selects them.

## Done when

- All three deployments are available.
- From `e418-client-allow`, TCP `8080` to `e418-api.e418-api.svc` succeeds.
- From `e418-client-deny`, that connection fails.

## Grade

```bash
./exam-4.18/verify/check.sh 11
```

Answer key, after you try: [solutions/11-network-policy.md](../solutions/11-network-policy.md) and [solutions/11-network-policy.sh](../solutions/11-network-policy.sh).
