# 09 — Service account and SCC

Walkthrough for [09-serviceaccount.sh](09-serviceaccount.sh) and [09-worker.yaml](09-worker.yaml).

The restricted SCC does not allow `runAsUser: 1000`. `anyuid` does. Grant it to the service account, not to `e418-ops`.

```bash
oc -n e418-secure create serviceaccount e418-worker
oc -n e418-secure create role e418-pod-reader --verb=get --verb=list --resource=pods
oc -n e418-secure create rolebinding e418-pod-reader \
  --role=e418-pod-reader --serviceaccount=e418-secure:e418-worker
oc adm policy add-scc-to-user anyuid -z e418-worker -n e418-secure
oc apply -f exam-4.18/solutions/09-worker.yaml
```

The subject on the SCC binding is `system:serviceaccount:e418-secure:e418-worker`. Task 25 removes that subject.

```bash
oc auth can-i get pods -n e418-secure --as=system:serviceaccount:e418-secure:e418-worker
oc auth can-i delete pods -n e418-secure --as=system:serviceaccount:e418-secure:e418-worker
oc auth can-i use securitycontextconstraints/anyuid --as=system:serviceaccount:e418-secure:e418-worker
```

Those answers are `yes`, `no`, and `yes`.

## Check

```bash
./exam-4.18/verify/check.sh 09
```
