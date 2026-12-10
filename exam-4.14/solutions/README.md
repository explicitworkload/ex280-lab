# Answer keys

The repository guide is [README](../../README.md). Try the task before you open these. Each walkthrough explains the steps. The shell scripts source `lib/common.sh` from the repository root and pin `--context` from `cluster.env`. They do not patch `oauth/cluster`.

| Task | Walkthrough | Script |
| --- | --- | --- |
| 01 | [01-probes.md](01-probes.md) | [01-probes.sh](01-probes.sh) |
| 02 | [02-scale-hpa.md](02-scale-hpa.md) | [02-scale-hpa.sh](02-scale-hpa.sh) |
| 03 | [03-rollback.md](03-rollback.md) | [03-rollback.sh](03-rollback.sh) |
| 04 | [04-imagestream.md](04-imagestream.md) | [04-imagestream.sh](04-imagestream.sh) |
| 05 | [05-storage.md](05-storage.md) | [05-storage.sh](05-storage.sh) |
| 06 | [06-statefulset.md](06-statefulset.md) | [06-statefulset.sh](06-statefulset.sh) |
| 07 | [07-scheduling.md](07-scheduling.md) | [07-scheduling.sh](07-scheduling.sh) |
| 08 | [08-cluster-inspect.md](08-cluster-inspect.md) | none |
| 09 | [09-cleanup.md](09-cleanup.md) | `E414_CLEANUP=yes ./09-cleanup.sh` |

Skills that are still on the 4.22 exam stay in the parent `solutions/` directory. See [../4.22-differences.md](../4.22-differences.md).
