# 04 — Image stream and trigger

## Scenario

Import an external image into an image stream in the project, run a deployment from that stream, and turn on an image-change trigger so a new import updates the pod.

## Constraints

- Namespace `e414-images`.
- ImageStream `e414-hello`, tag `latest`, imported from `quay.io/openshift/origin-hello-openshift:latest`.
- Deployment `e414-from-is`, container name `hello`, label `app=e414-from-is`, one replica, task 01 resource sizes.
- The container image comes from the image stream in this namespace.
- An image-change trigger on container `hello` tracks `e414-hello:latest`.
- The deployment is available.

The internal registry on this cluster is managed. The stream and the deployment must be in the same namespace so the default image-pull role can pull the imported tag.

## Done when

- Tag `latest` points at `origin-hello-openshift`, the trigger names `e414-hello:latest`, and the deployment is available.

## Grade

```bash
./exam-4.14/verify/check.sh 04
```

Answer key, after you try: [solutions/04-imagestream.md](../solutions/04-imagestream.md) and [solutions/04-imagestream.sh](../solutions/04-imagestream.sh).
