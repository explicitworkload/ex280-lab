# 06 — Quota and limit range

## Scenario

Cap project `e418-app` and give containers a default size so a pod that forgets resources still fits.

## Constraints

- ResourceQuota `e418-app-quota` in `e418-app`. Hard: pods `8`, `requests.cpu` `1`, `requests.memory` `1Gi`, `limits.cpu` `2`, `limits.memory` `2Gi`.
- LimitRange `e418-app-limits`, type `Container`. Max cpu `500m` and memory `512Mi`. Min cpu `10m` and memory `16Mi`. Default cpu `200m` and memory `256Mi`. Default request cpu `50m` and memory `64Mi`.

The hello deployment in later tasks uses requests `50m` / `64Mi` and limits `200m` / `256Mi`, which sit inside this range.

## Done when

- Both objects exist with those values.

## Grade

```bash
./exam-4.18/verify/check.sh 06
```

Answer key, after you try: [solutions/06-quotas.md](../solutions/06-quotas.md) and [solutions/06-quotas.sh](../solutions/06-quotas.sh).
