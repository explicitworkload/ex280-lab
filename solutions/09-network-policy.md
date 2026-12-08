# 09 — Network policy

Walkthrough for [09-network-policy.sh](09-network-policy.sh) and [09-network-policy.yaml](09-network-policy.yaml).

This cluster uses OVN-Kubernetes. Once a NetworkPolicy selects a pod, that pod accepts only the ingress the policy lists.

## 1. API and the two clients

In project `ex280-net`:

- `Deployment/ex280-api` and `Service/ex280-api` use image `quay.io/openshift/origin-hello-openshift:latest`, port 8080, label `app=ex280-api`.
- `Deployment/ex280-client-allow` is labeled `app=ex280-client` and `access=allow`.
- `Deployment/ex280-client-deny` is labeled `app=ex280-client` and `access=deny`.

Both clients use `registry.access.redhat.com/ubi9/ubi:latest` with command `/bin/sleep infinity`, so the pod stays up and has `/bin/bash` for the connectivity test. Resource requests match task 04 so the pods fit a project quota if `oc new-project` applied the task 03 template.

The script uses `oc new-project ex280-net --skip-config-write` when the project is missing.

## 2. Allow only the labeled client

```yaml
kind: NetworkPolicy
metadata:
  name: ex280-api-allow
  namespace: ex280-net
spec:
  podSelector:
    matchLabels:
      app: ex280-api
  policyTypes:
  - Ingress
  ingress:
  - from:
    - podSelector:
        matchLabels:
          access: allow
    ports:
    - protocol: TCP
      port: 8080
```

`podSelector` chooses the API pods. `policyTypes: [Ingress]` turns on ingress filtering for those pods. The `from` selector is evaluated in the same namespace, so only pods labeled `access=allow` may open TCP 8080. The deny client is labeled `access=deny`, so its connection is dropped.

## 3. Apply and wait

```bash
oc apply -f solutions/09-network-policy.yaml
oc -n ex280-net rollout status deployment/ex280-api
oc -n ex280-net rollout status deployment/ex280-client-allow
oc -n ex280-net rollout status deployment/ex280-client-deny
```

## 4. Test both paths

```bash
oc exec -n ex280-net deploy/ex280-client-allow -- \
  /bin/bash -c "timeout 5 /bin/bash -c 'echo >/dev/tcp/ex280-api/8080'"
oc exec -n ex280-net deploy/ex280-client-deny -- \
  /bin/bash -c "timeout 5 /bin/bash -c 'echo >/dev/tcp/ex280-api/8080'"
```

The allow command exits 0. The deny command hits `timeout` and exits non-zero because the policy never completes the TCP handshake. `ex280-api` is the service DNS name inside the namespace.

## Check

```bash
./verify/check.sh 09
```
