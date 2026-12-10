# 09 — Service account and SCC

Walkthrough for [09-serviceaccount.sh](09-serviceaccount.sh) and [09-worker.yaml](09-worker.yaml).

The restricted SCC does not allow `runAsUser: 1000`. `anyuid` does. Grant it to the service account, not to `e418-ops`.

```bash
oc -n e418-secure create serviceaccount e418-worker
oc -n e418-secure create role e418-pod-reader --verb=get --verb=list --resource=pods
oc -n e418-secure create rolebinding e418-pod-reader \
  --role=e418-pod-reader --serviceaccount=e418-secure:e418-worker
oc adm policy add-scc-to-user anyuid system:serviceaccount:e418-secure:e418-worker
oc apply -f exam-4.18/solutions/09-worker.yaml
```

Pass that full name. `-z e418-worker` means the service account in the current project, and on this client `-n e418-secure` does not change that. With your context project set to `default`, `-z` grants `anyuid` to a service account in `default`, and `can-i` for `e418-secure` stays `no`. Task 25 removes the `e418-secure` subject.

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
