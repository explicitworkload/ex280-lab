# 07 — Template and Helm

## Scenario

Ship one hello workload with an OpenShift template and another with Helm.

## Constraints

- Template `ex280-template` in `ex280-shop` with parameters `NAME` and `REPLICAS`. Processing it creates a Deployment. Instantiate `NAME=ex280-from-template` and `REPLICAS=1`.
- That deployment uses `quay.io/openshift/origin-hello-openshift:latest` and the same resource requests and limits as task 04. It is available.
- Namespace `ex280-helm`.
- Helm release name `ex280-web` in that namespace, deployed from a local chart. It creates Deployment `ex280-web` and Service `ex280-web` using the same hello image. The deployment is available.

## Done when

- The template object and `ex280-from-template` exist in `ex280-shop`.
- Helm shows release `ex280-web` as deployed, and `ex280-web` is available. The grader looks for the Helm release secret (`owner=helm`, `name=ex280-web`, `status=deployed`).

## Grade

```bash
./verify/check.sh 07
```

Answer key, after you try: [solutions/07-templates-helm.md](../solutions/07-templates-helm.md) and [solutions/07-templates-helm.sh](../solutions/07-templates-helm.sh).
