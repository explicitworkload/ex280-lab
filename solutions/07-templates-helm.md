# 07 — Template and Helm

Walkthrough for [07-templates-helm.sh](07-templates-helm.sh).

An OpenShift template is parameterized YAML stored on the cluster. A Helm chart is a directory on your workstation. This task uses one of each, in different namespaces.

## 1. OpenShift template

[07-template.yaml](07-template.yaml) is a `Template` named `ex280-template` in `ex280-shop`. Parameters:

- `NAME` becomes the Deployment name and the pod label. Written as `${NAME}` so it stays a string.
- `REPLICAS` becomes `spec.replicas`. Written as `${{REPLICAS}}`. The extra braces tell the template processor to insert a number. `${REPLICAS}` would insert a quoted string, and `replicas` has to be an integer.

```bash
oc apply -f solutions/07-template.yaml
oc process -n ex280-shop ex280-template NAME=ex280-from-template REPLICAS=1 | oc apply -f -
oc -n ex280-shop rollout status deployment/ex280-from-template
```

`oc process` fills in the parameters and prints the Deployment. `oc apply` creates it. The image is `quay.io/openshift/origin-hello-openshift:latest` with the same resource sizes as task 04.

## 2. Helm release

[07-chart](07-chart) is a local chart named `ex280-web`. `values.yaml` sets the replica count and the image. The templates render `Deployment/ex280-web` and `Service/ex280-web`.

```bash
oc create namespace ex280-helm
helm upgrade --install ex280-web solutions/07-chart \
  --kube-context "$CLUSTER_CONTEXT" \
  -n ex280-helm
oc -n ex280-helm rollout status deployment/ex280-web
```

`upgrade --install` installs the release on the first run and upgrades it on the next. Helm records the release in a secret labeled `owner=helm`, `name=ex280-web`, `status=deployed`. The grader looks for that secret.

The script creates `ex280-helm` with a Namespace manifest rather than `oc new-project`, so the task 03 project template quota is not applied to the Helm namespace.

## Check

```bash
oc get template ex280-template -n ex280-shop
helm list -n ex280-helm
./verify/check.sh 07
```
