# 13 — CronJob

Walkthrough for [13-cronjob.sh](13-cronjob.sh) and [13-cronjob.yaml](13-cronjob.yaml).

`*/5 * * * *` is minute, hour, day of month, month, day of week: every five minutes. `successfulJobsHistoryLimit: 2` keeps two finished jobs and deletes older ones. `restartPolicy: Never` belongs on the pod, because a Job replaces the pod instead of restarting it in place.

```bash
oc apply -f exam-4.18/solutions/13-cronjob.yaml
oc get cronjob e418-tick -n e418-jobs
```

The first job appears on the next fifth minute. The grade does not wait for it.

## Check

```bash
./exam-4.18/verify/check.sh 13
```
