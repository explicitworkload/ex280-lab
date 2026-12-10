# 20 — Image stream and trigger

This was on the EX280 4.14 blueprint. 4.18 and 4.22 keep image tags and digests and drop image streams and image-change triggers. Walkthrough for [20-imagestream.sh](20-imagestream.sh) and [20-from-is.yaml](20-from-is.yaml).

`import-image --confirm` creates the stream and the tag. The deployment image points at this cluster's internal registry so the pod pulls the imported tag. `set triggers --from-image` writes `image.openshift.io/triggers` so a new import of `e418-hello:latest` rolls the deployment.

```bash
oc -n e418-images import-image e418-hello:latest \
  --from=quay.io/openshift/origin-hello-openshift:latest \
  --confirm
oc apply -f exam-4.18/solutions/20-from-is.yaml
oc -n e418-images set triggers deployment/e418-from-is \
  --from-image=e418-hello:latest \
  -c hello
```

## Check

```bash
./exam-4.18/verify/check.sh 20
```
