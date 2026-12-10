# 24 — Read the version and deprecated API use

This was on the EX280 4.14 blueprint. Those bullets were removed for 4.18 and 4.22. There is no apply script. Do not start an upgrade.

```bash
oc get clusterversion version
oc get clusterversion version -o jsonpath='{.status.desired.version}{"\n"}{.status.conditions[?(@.type=="Available")].status}{"\n"}{.status.conditions[?(@.type=="Progressing")].status}{"\n"}'
oc get apirequestcount -o json | python3 -c '
import json, sys
data = json.load(sys.stdin)
for item in data.get("items") or []:
    status = item.get("status") or {}
    removed = status.get("removedInRelease") or ""
    if removed:
        print(item["metadata"]["name"], removed)
'
```

`Available=True` and `Progressing=False` means the cluster is not in an update. A non-empty `removedInRelease` is an API that newer releases drop. Reading it does not change the cluster.

## Check

```bash
./exam-4.18/verify/check.sh 24
```
