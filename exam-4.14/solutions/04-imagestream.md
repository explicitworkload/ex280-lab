# 04 — Image stream and trigger

Walkthrough for [04-imagestream.sh](04-imagestream.sh) and [04-from-is.yaml](04-from-is.yaml).

An image stream tag is a pointer in the project. `oc import-image` copies the tag metadata from Quay into `e414-hello:latest` and stores the image layers in the internal registry. The deployment then pulls `image-registry.openshift-image-registry.svc:5000/e414-images/e414-hello:latest`. Pods in the same namespace can pull that tag through the default `system:image-puller` binding.

Import before you apply the deployment. The tag has to exist or the pull fails.

```bash
oc -n e414-images import-image e414-hello:latest \
  --from=quay.io/openshift/origin-hello-openshift:latest \
  --confirm
oc apply -f exam-4.14/solutions/04-from-is.yaml
oc -n e414-images set triggers deployment/e414-from-is \
  --from-image=e414-hello:latest \
  -c hello
oc -n e414-images rollout status deployment/e414-from-is
```

`oc set triggers --from-image` writes the annotation `image.openshift.io/triggers`. When a later `oc import-image` moves tag `latest`, the deployment controller rolls out container `hello`. `--confirm` is what allows the import to replace an existing tag.

`oc describe imagestream e414-hello -n e414-images` shows the tag and the docker image reference. The reference should contain `origin-hello-openshift`.

## Check

```bash
./exam-4.14/verify/check.sh 04
```
