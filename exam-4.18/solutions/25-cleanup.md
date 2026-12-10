# 16 — Remove the 4.18 drills

Walkthrough for [25-cleanup.sh](25-cleanup.sh).

The script removes the extra ClusterRoleBinding subjects and the `anyuid` service account grant first. It deletes the grafana subscription and CSV in `e418-operators` before the namespaces, and it does not delete CustomResourceDefinitions. Users, identities, groups, and every `e418-` namespace go next.

The OAuth patch drops only provider `e418-htpasswd`. Every other provider stays, including `ex280-htpasswd` when that lab is installed. OAuth restarts only when that provider or its secret was present. If the cluster project template is still `e418-project-request`, the script restores `exam-4.18/.previous-template` or clears the field, then deletes the template.

If `self-provisioner` still has group subjects, one of them must be `system:authenticated` or `system:authenticated:oauth`. A missing binding is left missing. The script stops if the binding was pinned with `autoupdate=false` or if its groups were replaced.

```bash
E418_CLEANUP=yes ./exam-4.18/solutions/25-cleanup.sh
./exam-4.18/verify/check.sh 25
```

Without `E418_CLEANUP=yes` the script exits 2 and does not change the cluster.
