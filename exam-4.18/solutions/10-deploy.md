# 10 — Deploy, then update the replica count

Walkthrough for [10-deploy.sh](10-deploy.sh) and [08-hello.yaml](08-hello.yaml).

The manifest starts at one replica. Scaling is the update. A later `oc apply` of that manifest sets the count back to one, so scale again after an apply.

```bash
oc apply -f exam-4.18/solutions/08-hello.yaml
oc -n e418-app scale deployment/e418-hello --replicas=2
oc -n e418-app rollout status deployment/e418-hello
oc get deploy,svc -n e418-app
```

The service selector `app=e418-hello` must match the pod labels. Port `8080` is what the route and the grade look at.

## Check

```bash
./exam-4.18/verify/check.sh 10
```
