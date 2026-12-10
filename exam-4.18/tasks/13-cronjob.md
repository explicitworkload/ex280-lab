# 13 — CronJob

## Scenario

Schedule a short job every five minutes in its own project.

## Constraints

- Namespace `e418-jobs`.
- CronJob `e418-tick`, schedule `*/5 * * * *`, `successfulJobsHistoryLimit` `2`.
- Container name `tick`, image `registry.access.redhat.com/ubi9/ubi:latest`, command `/bin/bash -c 'echo tick'`, resource sizes from task 08.
- `restartPolicy` `Never`.

The grade checks the schedule and the history limit. It does not wait for the first run.

## Done when

- The CronJob exists with that schedule and history limit.

## Grade

```bash
./exam-4.18/verify/check.sh 13
```

Answer key, after you try: [solutions/13-cronjob.md](../solutions/13-cronjob.md) and [solutions/13-cronjob.sh](../solutions/13-cronjob.sh).
