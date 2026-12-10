# 20 — Image stream and trigger

This was on the EX280 4.14 blueprint as "manage image streams" and "use triggers to manage images." 4.18 and 4.22 keep "identify images using tags and digests" and drop image streams and image-change triggers. The same drill lives in [exam-4.14 task 04](../../exam-4.14/tasks/04-imagestream.md).

## Scenario

Import an external image into an image stream, run a deployment from that stream, and turn on an image-change trigger.

## Constraints

- Namespace `e418-images`.
- ImageStream `e418-hello`, tag `latest`, imported from `quay.io/openshift/origin-hello-openshift:latest`.
- Deployment `e418-from-is`, container name `hello`, label `app=e418-from-is`, one replica, task 17 resource sizes.
- The container image comes from this namespace's image stream.
- An image-change trigger on container `hello` tracks `e418-hello:latest`.
- The deployment is available.

## Done when

- Tag `latest` points at `origin-hello-openshift`, the trigger names `e418-hello:latest`, and the deployment is available.

## Grade

```bash
./exam-4.18/verify/check.sh 20
```

Answer key, after you try: [solutions/20-imagestream.md](../solutions/20-imagestream.md) and [solutions/20-imagestream.sh](../solutions/20-imagestream.sh).
