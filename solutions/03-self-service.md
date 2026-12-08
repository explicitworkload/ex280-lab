# 03 — Quotas, limit ranges, and the project template

Walkthrough for [03-self-service.sh](03-self-service.sh) and [03-self-service.yaml](03-self-service.yaml).

Three different objects cap resources, and they are not interchangeable:

- A `ResourceQuota` caps one project.
- A `LimitRange` fills in, or rejects, the CPU and memory on individual containers.
- A `ClusterResourceQuota` caps a set of projects selected by label.

## 1. Cap the shop project

Apply `ResourceQuota/ex280-shop-quota` in `ex280-shop`:

- `pods: 10`
- `requests.cpu: 2`, `requests.memory: 2Gi`
- `limits.cpu: 4`, `limits.memory: 4Gi`

Pods that would push the project past any of those totals stay pending. Requests and limits are counted separately.

## 2. Set container defaults

Apply `LimitRange/ex280-shop-limits` with `type: Container`:

| Field | CPU | Memory |
| --- | --- | --- |
| max | 1 | 1Gi |
| min | 10m | 16Mi |
| default | 200m | 256Mi |
| defaultRequest | 50m | 64Mi |

`default` and `defaultRequest` are written onto a container that omits limits or requests. `min` and `max` reject a container that asks for less or more. Later deployments in this lab request `50m` / `64Mi` and limit `200m` / `256Mi` so they fit inside this range.

## 3. Add a cluster quota for the developers' projects

```yaml
apiVersion: quota.openshift.io/v1
kind: ClusterResourceQuota
metadata:
  name: ex280-developers-quota
spec:
  selector:
    labels:
      matchLabels:
        ex280.lab/quota-group: ex280-developers
  quota:
    hard:
      pods: "20"
      requests.cpu: "4"
      requests.memory: 8Gi
      limits.cpu: "8"
      limits.memory: 8Gi
```

The selector matches labels on the project, not membership of the `ex280-developers` group by itself. Label the shop project so this quota applies to it:

```bash
oc label namespace ex280-shop ex280.lab/quota-group=ex280-developers --overwrite
```

Leave that label off the project template. The template runs for every new project on the cluster, and this quota should cover only the developers' projects.

## 4. Install the project request template

`oc adm create-bootstrap-project-template` shows the platform's default template. The lab template keeps that shape and adds two things:

- label `ex280.lab/managed=true` on the new `Project`
- `ResourceQuota/ex280-default-quota` with pods `20`, requests.cpu `2`, requests.memory `4Gi`, limits.cpu `4`, limits.memory `8Gi`

It still declares `PROJECT_NAME`, `PROJECT_DISPLAYNAME`, `PROJECT_DESCRIPTION`, `PROJECT_ADMIN_USER`, and `PROJECT_REQUESTING_USER`, and it still binds `${PROJECT_ADMIN_USER}` to the `admin` role. OpenShift substitutes those parameters when someone runs `oc new-project`.

Point the cluster at it:

```bash
oc patch project.config.openshift.io cluster --type=merge \
  -p '{"spec":{"projectRequestTemplate":{"name":"ex280-project-request"}}}'
```

From then on, every new project on this cluster is created from `ex280-project-request`. Task 15 clears that pointer.

## Check

```bash
oc get resourcequota,limitrange -n ex280-shop
oc get clusterresourcequota ex280-developers-quota
oc get template ex280-project-request -n openshift-config
./verify/check.sh 03
```
