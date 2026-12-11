# 12 — CronJob

Walkthrough for [12-jobs.sh](12-jobs.sh) and [12-jobs.yaml](12-jobs.yaml).

A CronJob creates a Job on a schedule. The container image is `registry.access.redhat.com/ubi9/ubi:latest` because that image has a shell and exits when the command finishes. `hello-openshift` would stay running, so the child Job would never complete.

## 1. Namespace

```bash
oc create namespace ex280-jobs
```

Creating a Namespace skips the task 03 project template, which keeps the job pods out of that default quota.

## 2. CronJob

`CronJob/ex280-tick`:

- `schedule: "*/1 * * * *"` is the first minute field set to every minute, then hour, day of month, month, and day of week.
- `concurrencyPolicy: Forbid` skips a new run if the previous Job is still going.
- `successfulJobsHistoryLimit: 3` keeps three successful child Jobs.
- the pod template uses `restartPolicy: Never` and command `echo tick`.

The CronJob does not succeed at the moment you create it. Within a minute it creates a child Job, and that Job's `status.succeeded` becomes 1. `status.lastSuccessfulTime` on the CronJob is set at the same time.

A Job pod template is immutable after the child Job is created. To change the CronJob command, edit the CronJob. The next child Job picks up the new template.

## Check

```bash
oc -n ex280-jobs get cronjob,job
./verify/check.sh 12
```

If the check fails immediately after apply, wait for the next minute and grade again.
