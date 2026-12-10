# 08 — Read the version and deprecated API use

There is no apply script. These commands only read the cluster.

## Version and upgrade state

```bash
oc get clusterversion
oc get clusterversion version -o jsonpath='{.status.desired.version}{"\n"}'
oc adm upgrade
```

`status.desired.version` is the release the cluster wants. Condition `Available=True` means that release is serving. Condition `Progressing=False` means an upgrade is not running. `oc adm upgrade` prints the channel and whether a newer image is recommended.

Stop there. `oc adm upgrade --to` and `oc adm upgrade --to-latest` start a platform upgrade. That replaces OpenShift for everyone on this sandbox.

The cluster ID, if a support case asks for it, is:

```bash
oc get clusterversion version -o jsonpath='{.spec.clusterID}{"\n"}'
```

## Deprecated APIs

```bash
oc get apirequestcounts -o custom-columns='NAME:.metadata.name,REMOVED:.status.removedInRelease,CURRENT:.status.currentHour.requestCount' | awk 'NR==1 || $2 != "<none>"'
```

A row with `removedInRelease` set means clients have called an API that is scheduled for removal. An empty result means nothing in the recent window was counted against a removed API. This does not change the cluster.

## Must-gather

`oc adm must-gather` writes a directory of cluster state on your machine. It can contain secrets. Do not commit that directory, and do not upload it as part of this lab. The published 4.22 objectives do not ask for a support bundle. If you do run it, pack it only for yourself:

```bash
id="$(oc get clusterversion version -o jsonpath='{.spec.clusterID}')"
# after must-gather has created its directory
# tar cvaf "student-${id}.tar.gz" must-gather.local.*
```

## Check

```bash
./exam-4.14/verify/check.sh 08
```

The check passes when the version is available, an upgrade is not progressing, and no node carries taint `e414.lab/schedule`. It does not look for a tar file.
