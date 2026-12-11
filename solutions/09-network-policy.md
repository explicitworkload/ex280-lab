# 09 — Network policy

Walkthrough for [09-network-policy.sh](09-network-policy.sh) and [09-network-policy.yaml](09-network-policy.yaml).

The database project accepts ingress only from the allow client in the checker project. Once a NetworkPolicy selects a pod, that pod accepts only the ingress the policy lists.

## 1. Two projects

`ex280-db` holds `Deployment/ex280-db` and `Service/ex280-db`. The service port and the target port are both `8080`. A target port that is not the container port makes both clients time out, because the policy is matching the pod port.

`ex280-check` holds the two clients. The namespace label is `ex280.lab/network=clients`. The allow client is labeled `access=allow`. The deny client is labeled `access=deny`. Both sleep so the pod stays up for the TCP test.

The manifest creates both namespaces. `oc new-project` would also run the task 03 project template.

## 2. One from entry for the namespace and the pod

```yaml
spec:
  podSelector:
    matchLabels:
      app: ex280-db
  policyTypes:
  - Ingress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          ex280.lab/network: clients
      podSelector:
        matchLabels:
          access: allow
    ports:
    - protocol: TCP
      port: 8080
```

`namespaceSelector` and `podSelector` in the same `from` entry are combined. The client must be in a namespace with that label and the pod must have `access=allow`. A second `from` entry would allow a pod that matches either selector.

## 3. Apply and test

```bash
oc apply -f solutions/09-network-policy.yaml
oc exec -n ex280-check deploy/ex280-client-allow -- \
  /bin/bash -c "timeout 5 /bin/bash -c 'echo >/dev/tcp/ex280-db.ex280-db.svc/8080'"
oc exec -n ex280-check deploy/ex280-client-deny -- \
  /bin/bash -c "timeout 5 /bin/bash -c 'echo >/dev/tcp/ex280-db.ex280-db.svc/8080'"
```

The allow command exits 0. The deny command hits `timeout` and exits non-zero. The host is the service DNS name in the database namespace. The short name `ex280-db` does not resolve from `ex280-check`.

## Check

```bash
./verify/check.sh 09
```
