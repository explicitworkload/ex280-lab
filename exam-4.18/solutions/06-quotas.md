# 06 — Quota and limit range

Walkthrough for [06-quotas.sh](06-quotas.sh) and [06-quota.yaml](06-quota.yaml).

The ResourceQuota counts requests and limits for the whole project. The LimitRange fills in a container that omits resources, and rejects a container outside min and max. Apply the quota before you create many pods. The hello deployment's `50m` / `64Mi` request and `200m` / `256Mi` limit fit this range and the quota.

```bash
oc apply -f exam-4.18/solutions/06-quota.yaml
oc describe quota e418-app-quota -n e418-app
oc describe limitrange e418-app-limits -n e418-app
```

## Check

```bash
./exam-4.18/verify/check.sh 06
```
