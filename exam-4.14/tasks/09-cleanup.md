# 09 — Remove the 4.14 drills

## Scenario

Delete the `e414` projects. Leave the parent `ex280` lab, `rhbk`, storage classes, and node taints as they are.

## Constraints

- The cleanup script must refuse to run unless `E414_CLEANUP=yes`.
- Delete namespaces `e414-probes`, `e414-scale`, `e414-release`, `e414-images`, `e414-data`, and `e414-place`.
- Namespace deletion removes the claims, including `data-e414-db-0`. Do not delete StorageClasses.
- Do not patch `oauth/cluster` and do not taint or untaint nodes.

## Done when

- Those namespaces are gone and `clusterversion` is still available.

## Grade

```bash
E414_CLEANUP=yes ./exam-4.14/solutions/09-cleanup.sh
./exam-4.14/verify/check.sh 09
```

Answer key: [solutions/09-cleanup.md](../solutions/09-cleanup.md) and [solutions/09-cleanup.sh](../solutions/09-cleanup.sh).
