# 07 — Template and Helm

## Scenario

Ship the hello image twice, with two different tools. An OpenShift template is an object you create on the cluster. A Helm chart is a directory you write on your workstation. You create both. `solutions/07-template.yaml` and `solutions/07-chart/` are the answer key, listed at the bottom, after you try.

## Constraints

Template, in `ex280-shop`:

- Create `Template` `ex280-template`. Leave that object in place after you instantiate it. The grader reads it.
- It declares parameters `NAME` and `REPLICAS`, and its objects include one Deployment.
- `NAME` is substituted as text, `${NAME}`. Use it as the Deployment name. `REPLICAS` is substituted as a number, `${{REPLICAS}}`, because `spec.replicas` has to be an integer. `${REPLICAS}` inserts a quoted string, and the API rejects the Deployment.
- Instantiate `NAME=ex280-from-template` and `REPLICAS=1`. `oc process` prints the Deployment. Apply that output. Processing does not remove the Template.
- The Deployment uses `quay.io/openshift/origin-hello-openshift:latest`. Requests are cpu `50m` and memory `64Mi`. Limits are cpu `200m` and memory `256Mi`. Those sizes fit the task 03 limit range in `ex280-shop`. The Deployment is available.

Helm, in `ex280-helm`:

- Create the namespace with `oc create namespace ex280-helm`. `oc new-project` runs the task 03 project-request template, which adds that template's label and quota. This namespace stays outside that template.
- Write a local chart. The directory name is yours. The grader does not read the chart files.
- Install it with Helm as release `ex280-web` in `ex280-helm`:

```bash
helm upgrade --install ex280-web <your-chart-directory> -n ex280-helm
```

- That command writes a release secret labeled `owner=helm`, `name=ex280-web`, `status=deployed`. The grader looks for that secret. Rendering the chart and applying the YAML with `oc apply` creates the workload and skips the secret.
- The release creates Deployment `ex280-web` and Service `ex280-web`. The Deployment uses the same hello image and is available.
- The console installs charts that are already in a cluster HelmChartRepository. It has no upload for this local directory.

## Done when

- `Template` `ex280-template` is in `ex280-shop`, declares `NAME` and `REPLICAS`, and contains a Deployment.
- Deployment `ex280-from-template` in `ex280-shop` is available and runs the hello image.
- Namespace `ex280-helm` exists. Deployment `ex280-web` there is available and runs the hello image. Service `ex280-web` exists.
- A secret in `ex280-helm` carries labels `owner=helm`, `name=ex280-web`, and `status=deployed`.

## Grade

```bash
./verify/check.sh 07
```

Answer key, after you try: [solutions/07-templates-helm.md](../solutions/07-templates-helm.md) and [solutions/07-templates-helm.sh](../solutions/07-templates-helm.sh).
