# 08 — TLS route

## Scenario

A route for the shop hello service is already created with edge termination. Put the certificate and key from this directory on that route. Leave the default ingress controller alone.

## Setup

This writes `tls.crt` and `tls.key` next to the script, and it creates or resets route `ex280-hello-tls` in `ex280-shop` with edge termination and no custom certificate. Task 04's service `ex280-hello` must already exist.

```bash
./tasks/setup/08-certs.sh
```

Run it again to replace the files and clear a certificate you already put on the route.

## Constraints

- Read `IngressController` `default` in `openshift-ingress-operator`. Its domain stays the `APPS_DOMAIN` value in `cluster.env`. Leave its endpoint publishing as the cluster already has it.
- Route `ex280-hello-tls` already targets service `ex280-hello`, host `ex280-hello-tls.<APPS_DOMAIN>`, termination `edge`.
- Set `spec.tls.certificate` from `tasks/setup/tls.crt` and `spec.tls.key` from `tasks/setup/tls.key`.
- The certificate's name is that route host. The route is admitted.

## Done when

- The default ingress controller is unchanged and the TLS route is admitted with the certificate from the setup files.

## Grade

```bash
./verify/check.sh 08
```

Answer key, after you try: [solutions/08-tls-routes.md](../solutions/08-tls-routes.md) and [solutions/08-tls-routes.sh](../solutions/08-tls-routes.sh).
