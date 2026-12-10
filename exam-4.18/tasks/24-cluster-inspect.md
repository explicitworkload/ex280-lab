# 24 — Read the version and deprecated API use

This was on the EX280 4.14 blueprint as "update an OpenShift cluster" and "identify deprecated Kubernetes API usage." Those bullets were removed for 4.18 and 4.22. Do not start an upgrade. The same read-only drill lives in [exam-4.14 task 08](../../exam-4.14/tasks/08-cluster-inspect.md).

## Scenario

Find the running OpenShift version, whether an upgrade is in progress, and whether any deprecated APIs were called recently. Do not collect a must-gather bundle unless you need one locally, and do not put that bundle in this git repository.

## Constraints

- Read `clusterversion/version`.
- Leave `status.desired.version` on the release that is already installed.
- Do not run `oc adm upgrade --to` or `oc adm upgrade --to-latest`.
- Do not add a taint with key `e418.lab/schedule`.

## Done when

- You can say the desired version, whether `Available` is true, and whether `Progressing` is false.
- The grader checks those conditions. It also passes before you run the commands, as long as nobody has started an upgrade or added the lab taint.

## Grade

```bash
./exam-4.18/verify/check.sh 24
```

Answer key, after you try: [solutions/24-cluster-inspect.md](../solutions/24-cluster-inspect.md). There is no apply script.
