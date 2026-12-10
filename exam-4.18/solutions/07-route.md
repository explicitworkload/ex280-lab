# 07 — Edge route with your certificate

Walkthrough for [07-route.sh](07-route.sh).

Edge termination means the router presents the certificate and talks HTTP to the service. The certificate's SAN must be the route host, `e418-hello.<apps-domain>`. An empty certificate uses the router's default wildcard. This task supplies both `--cert` and `--key`.

The script also applies [08-hello.yaml](08-hello.yaml) so the service exists.

```bash
host="e418-hello.${APPS_DOMAIN}"
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout tls.key -out tls.crt \
  -subj "/CN=${host}" \
  -addext "subjectAltName=DNS:${host}"
oc create route edge e418-hello -n e418-app \
  --service=e418-hello --hostname="${host}" --port=http \
  --cert=tls.crt --key=tls.key --insecure-policy=Redirect
oc get route e418-hello -n e418-app
```

`Admitted=True` can take a few seconds. Grade again if the first check says the route is not admitted.

## Check

```bash
./exam-4.18/verify/check.sh 07
```
