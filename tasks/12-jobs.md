# 12 — Job and CronJob

## Scenario

Run a one-shot job and a cron job that keeps succeeding.

## Constraints

- Namespace `ex280-jobs`.
- `Job` `ex280-once` completes successfully. Image `registry.access.redhat.com/ubi9/ubi:latest`, command that prints `once` and exits 0, `restartPolicy: Never`.
- `CronJob` `ex280-tick`, schedule `*/1 * * * *`, same image, command that prints `tick` and exits 0.

## Done when

- `ex280-once` has `status.succeeded` of at least 1.
- `ex280-tick` uses that schedule and has a successful child job. Wait one minute after you create it, then grade.

## Grade

```bash
./verify/check.sh 12
```

Answer key, after you try: [solutions/12-jobs.md](../solutions/12-jobs.md) and [solutions/12-jobs.sh](../solutions/12-jobs.sh).
