# 07 — Edge route with your certificate

## Scenario

Expose `e418-hello` on an edge route that presents a certificate you created for that hostname.

## Constraints

- Project `e418-app`. Service `e418-hello` port `8080` selects `app=e418-hello`. Task 10 creates the deployment behind that service. This task may create the service if it is missing.
- Route `e418-hello`, hostname `e418-hello.<apps-domain>` from `cluster.env`, TLS termination `edge`, insecure policy `Redirect`.
- The route's certificate and key match that hostname. The certificate is not the router's default empty certificate.

## Done when

- The route is admitted, termination is `edge`, and `tls.certificate` is set.

## Grade

```bash
./exam-4.18/verify/check.sh 07
```

Answer key, after you try: [solutions/07-route.md](../solutions/07-route.md) and [solutions/07-route.sh](../solutions/07-route.sh).
