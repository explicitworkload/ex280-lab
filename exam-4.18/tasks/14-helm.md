# 14 — Helm release

## Scenario

Install a local Helm chart as release `e418-web` in project `e418-helm`.

## Constraints

- Chart under `exam-4.18/solutions/14-chart`. One replica. Image `quay.io/openshift/origin-hello-openshift:latest`.
- The Deployment is named `e418-web`, label `app=e418-web`, container port `8080`, resource sizes from task 08.
- `helm upgrade --install` so a second run updates the release instead of failing.

## Done when

- The deployment is available with one replica and the chart label is present.

## Grade

```bash
./exam-4.18/verify/check.sh 14
```

Answer key, after you try: [solutions/14-helm.md](../solutions/14-helm.md) and [solutions/14-helm.sh](../solutions/14-helm.sh).
