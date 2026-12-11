# 12 — CronJob

## Scenario

Run a cron job that keeps succeeding. One schedule is the whole task.

## Constraints

- Namespace `ex280-jobs`.
- `CronJob` `ex280-tick`, schedule `*/1 * * * *`.
- Image `registry.access.redhat.com/ubi9/ubi:latest`, command that prints `tick` and exits 0, `restartPolicy: Never`.

## Done when

- `ex280-tick` uses that schedule and has a successful child job. Wait one minute after you create it, then grade.

## Grade

```bash
./verify/check.sh 12
```

Answer key, after you try: [solutions/12-jobs.md](../solutions/12-jobs.md) and [solutions/12-jobs.sh](../solutions/12-jobs.sh).
