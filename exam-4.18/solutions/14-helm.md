# 14 — Helm release

Walkthrough for [14-helm.sh](14-helm.sh) and the chart in [14-chart](14-chart).

`helm upgrade --install` creates the release or updates it. The kube context has to be the admin context from `cluster.env`, or Helm writes into whatever cluster your current context points at.

```bash
helm upgrade --install e418-web exam-4.18/solutions/14-chart -n e418-helm --create-namespace
oc -n e418-helm rollout status deployment/e418-web
oc get deploy e418-web -n e418-helm --show-labels
```

The deployment label `helm.sh/chart=e418-web-0.1.0` is how you can see which chart version produced the object.

## Check

```bash
./exam-4.18/verify/check.sh 14
```
