# 12 — Job and CronJob

Walkthrough for [12-jobs.sh](12-jobs.sh) and [12-jobs.yaml](12-jobs.yaml).

A Job runs until it succeeds once. A CronJob creates a Job on a schedule. Both use `registry.access.redhat.com/ubi9/ubi:latest` because that image has a shell and exits when the command finishes. `hello-openshift` would stay running, so a Job that used it would never complete.

## 1. Namespace

```bash
oc create namespace ex280-jobs
```

Creating a Namespace skips the task 03 project template, which keeps the job pods out of that default quota.

## 2. One-shot Job

`Job/ex280-once`:

- `restartPolicy: Never` is required on a Job pod. `Always` is rejected.
- `backoffLimit: 1` retries a failed pod once.
- command `["/bin/bash", "-c", "echo once"]` prints and exits 0.

`status.succeeded` becomes at least 1 when the pod completes. The script waits for that condition:

```bash
oc apply -f solutions/12-jobs.yaml
oc -n ex280-jobs wait --for=condition=complete job/ex280-once --timeout=180s
```

A Job's pod template is immutable after creation. To change the command you delete the Job and create it again.

## 3. CronJob

`CronJob/ex280-tick`:

- `schedule: "*/1 * * * *"` is the first minute field set to every minute, then hour, day of month, month, and day of week.
- `concurrencyPolicy: Forbid` skips a new run if the previous Job is still going.
- `successfulJobsHistoryLimit: 3` keeps three successful child Jobs.
- the pod template uses the same image and `restartPolicy: Never`, with command `echo tick`.

The CronJob does not succeed at the moment you create it. Within a minute it creates a child Job, and that Job's `status.succeeded` becomes 1. `status.lastSuccessfulTime` on the CronJob is set at the same time.

## Check

```bash
oc -n ex280-jobs get job,cronjob
./verify/check.sh 12
```

If the CronJob check fails immediately after apply, wait for the next minute and grade again.
