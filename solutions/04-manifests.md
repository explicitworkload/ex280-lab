# 04 — Deploy from a manifest

Walkthrough for [04-manifests.sh](04-manifests.sh) and [04-hello.yaml](04-hello.yaml).

One YAML file creates the deployment, the service, and the route. `oc apply -f` submits all three documents.

## 1. Deployment

`Deployment/ex280-hello` in `ex280-shop`:

- container name `hello`, so the task 06 Kustomize patch can find it by name
- image `quay.io/openshift/origin-hello-openshift:latest`
- container port `8080` named `http` (that image listens on 8080)
- pod label and selector `app=ex280-hello`
- requests `50m` / `64Mi`, limits `200m` / `256Mi`
- 1 replica

The selector and the pod labels have to match. If they differ, the deployment creates pods that it does not own. The resource sizes sit inside the limit range from task 03, and one replica fits inside the shop quota.

## 2. Service

`Service/ex280-hello` is `ClusterIP`. Port `8080` targets port `8080` on pods labeled `app=ex280-hello`. A ClusterIP is reachable only from inside the cluster. The route is what publishes it.

## 3. Route

`Route/ex280-hello` uses TLS termination `edge` and host `ex280-hello.<apps-domain>`. Edge termination means the router decrypts HTTPS and talks HTTP to the service. Leaving the certificate fields empty makes the route use the router's default wildcard certificate. `insecureEdgeTerminationPolicy: Redirect` sends plain HTTP to HTTPS.

`targetPort: http` is the port name from the service, not a container port number.

## 4. Wait until it is serving

```bash
oc apply -f solutions/04-hello.yaml
oc -n ex280-shop rollout status deployment/ex280-hello --timeout=180s
oc get route ex280-hello -n ex280-shop
```

An admitted route has condition `Admitted=True`. A missing admission usually means the host is outside the ingress domain or another route already owns that host.

## Check

```bash
./verify/check.sh 04
```
