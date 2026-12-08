# 08 — TLS route

Walkthrough for [08-tls-routes.sh](08-tls-routes.sh).

Task 04's route uses the router's default certificate. This route presents a certificate you generate for one hostname.

## 1. Read the default ingress controller

```bash
oc get ingresscontroller default -n openshift-ingress-operator \
  -o jsonpath='domain={.status.domain}{"\n"}publishing={.status.endpointPublishingStrategy.type}{"\n"}'
```

The domain should be the apps domain in `cluster.env`, and publishing should stay `LoadBalancerService`. This step is only a read. Changing that controller affects every route on the cluster.

## 2. Create a certificate for the route host

```bash
host="ex280-hello-tls.${APPS_DOMAIN}"
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout tls.key -out tls.crt \
  -subj "/CN=${host}" \
  -addext "subjectAltName=DNS:${host}"
```

`-nodes` leaves the key unencrypted so the router can read it. The subject alternative name has to contain the route host. A certificate whose only name is a different host will not match what the grader checks, and browsers will reject it.

## 3. Create the edge route with that certificate

```bash
oc create route edge ex280-hello-tls \
  -n ex280-shop \
  --service=ex280-hello \
  --hostname="$host" \
  --port=http \
  --cert=tls.crt \
  --key=tls.key \
  --insecure-policy=Redirect \
  --dry-run=client -o yaml | oc apply -f -
```

`--cert` and `--key` land in `spec.tls.certificate` and `spec.tls.key`. Edge termination still decrypts at the router. The route targets the same `ex280-hello` service as task 04, on the port named `http`. `--dry-run=client | oc apply` updates the route if you regenerate the certificate.

The script deletes the temporary key and certificate files after apply. The copies that matter are the ones stored on the route.

## Check

```bash
oc get route ex280-hello-tls -n ex280-shop \
  -o jsonpath='{.status.ingress[*].conditions[?(@.type=="Admitted")].status}{"\n"}'
./verify/check.sh 08
```

Admission is `True` when the host is on the ingress domain and the certificate and key parse as a pair.
