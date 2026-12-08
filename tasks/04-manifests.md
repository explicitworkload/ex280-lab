# 04 — Deploy from a manifest

## Scenario

Publish the shop hello service inside `ex280-shop` from YAML.

## Constraints

- Deployment `ex280-hello`, container name `hello`.
- Image `quay.io/openshift/origin-hello-openshift:latest`, container port `8080`.
- Pod label and selector `app=ex280-hello`.
- Requests cpu `50m` and memory `64Mi`. Limits cpu `200m` and memory `256Mi`. Those sizes sit inside the task 03 limit range.
- Start at 1 replica. Task 06 raises it to 2.
- Service `ex280-hello`, type `ClusterIP`, port `8080`, selector `app=ex280-hello`.
- Route `ex280-hello`, TLS termination `edge`, host `ex280-hello.apps.ocp.76rfz.sandbox502.opentlc.com`, target service `ex280-hello`. The default router certificate is enough for this route. Task 08 adds a second route with your own certificate.

## Done when

- The deployment is available, the service is ClusterIP, and the route is admitted.

## Grade

```bash
./verify/check.sh 04
```

Answer key, after you try: [solutions/04-manifests.md](../solutions/04-manifests.md) and [solutions/04-manifests.sh](../solutions/04-manifests.sh).
