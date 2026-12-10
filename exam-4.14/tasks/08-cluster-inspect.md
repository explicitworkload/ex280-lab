# 08 — Read the version and deprecated API use

## Scenario

Find the running OpenShift version, whether an upgrade is in progress, and whether any deprecated APIs were called recently. Do not start an upgrade. Do not collect a must-gather bundle unless you need one locally, and do not put that bundle in this git repository.

## Constraints

- Read `clusterversion/version`.
- Leave `status.desired.version` on the release that is already installed.
- Do not run `oc adm upgrade --to` or `oc adm upgrade --to-latest`.
- Do not add a taint with key `e414.lab/schedule`.

An upgrade of this sandbox replaces the platform for everyone using it. Deprecated-API review and `oc adm must-gather` are inspection commands. A must-gather archive can contain secrets.

## Done when

- You can say the desired version, whether `Available` is true, and whether `Progressing` is false.
- The grader checks those conditions. It also passes before you run the commands, as long as nobody has started an upgrade or added the lab taint.

## Grade

```bash
./exam-4.14/verify/check.sh 08
```

Answer key, after you try: [solutions/08-cluster-inspect.md](../solutions/08-cluster-inspect.md). There is no apply script.
