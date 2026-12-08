# 08 — TLS route

## Scenario

Inspect the default ingress path, leave it alone, and add a second route that presents a certificate you generate.

## Constraints

- Read `IngressController` `default` in `openshift-ingress-operator`. Its domain stays `apps.ocp.76rfz.sandbox502.opentlc.com` and its endpoint publishing stays `LoadBalancerService`.
- Route `ex280-hello-tls` in `ex280-shop` targets service `ex280-hello`.
- Host `ex280-hello-tls.apps.ocp.76rfz.sandbox502.opentlc.com`.
- Termination `edge` or `reencrypt`, with `tls.certificate` and `tls.key` set from a certificate whose name is that host.
- The route is admitted.

## Done when

- The default ingress controller is unchanged and the TLS route is admitted with your certificate.

## Grade

```bash
./verify/check.sh 08
```

Answer key, after you try: [solutions/08-tls-routes.md](../solutions/08-tls-routes.md) and [solutions/08-tls-routes.sh](../solutions/08-tls-routes.sh).
