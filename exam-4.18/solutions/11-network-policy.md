# 11 — Cross-namespace network policy

Walkthrough for [11-network-policy.sh](11-network-policy.sh) and [11-network-policy.yaml](11-network-policy.yaml).

A NetworkPolicy selects pods in its own namespace. Ingress rules decide who may connect to them. Once any policy selects `app=e418-api` and lists `Ingress`, traffic that does not match a rule is dropped. Pods in other namespaces are not special. They match only if a rule says so.

The allow rule puts `namespaceSelector` and `podSelector` in the same `from` entry. Both have to match: the client namespace needs `e418.lab/net=client`, and the client pod needs `access=allow`. Two separate `from` entries would OR the selectors and would let every pod in the client namespace through.

```bash
oc apply -f exam-4.18/solutions/11-network-policy.yaml
oc -n e418-api rollout status deployment/e418-api
oc -n e418-client rollout status deployment/e418-client-allow
oc -n e418-client rollout status deployment/e418-client-deny
```

The service DNS name from the other namespace is `e418-api.e418-api.svc`. The short name `e418-api` works only inside `e418-api`.

```bash
oc exec -n e418-client deploy/e418-client-allow -- \
  /bin/bash -c "timeout 5 /bin/bash -c 'echo >/dev/tcp/e418-api.e418-api.svc/8080'"
oc exec -n e418-client deploy/e418-client-deny -- \
  /bin/bash -c "timeout 5 /bin/bash -c 'echo >/dev/tcp/e418-api.e418-api.svc/8080'"
```

The allow command exits 0. The deny command exits non-zero when the timeout fires.

Parent task 09 is the same idea inside one namespace. The extra piece here is the namespace label.

## Check

```bash
./exam-4.18/verify/check.sh 11
```
