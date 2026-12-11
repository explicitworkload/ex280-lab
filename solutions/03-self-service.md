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

## 3. Create the project request template, then point the cluster at it

`Template/ex280-project-request` does not exist until you create it. OpenShift will not fill one in for you. Start from a template that already knows how to create a project, edit that copy, and apply it into `openshift-config`.

See whether the cluster already has a project request template:

```bash
oc get project.config.openshift.io cluster -o jsonpath='{.spec.projectRequestTemplate.name}{"\n"}'
```

If that prints nothing, write out the platform default:

```bash
oc adm create-bootstrap-project-template -o yaml > project-request.yaml
```

If it prints a name, load that existing template instead. Do not delete it.

```bash
oc get template <that-name> -n openshift-config -o yaml > project-request.yaml
```

Edit `project-request.yaml`:

- `metadata.name` is `ex280-project-request` and `metadata.namespace` is `openshift-config`.
- Keep the `Project` object, the `RoleBinding` that binds `${PROJECT_ADMIN_USER}` to `admin`, and the five parameters `PROJECT_NAME`, `PROJECT_DISPLAYNAME`, `PROJECT_DESCRIPTION`, `PROJECT_ADMIN_USER`, and `PROJECT_REQUESTING_USER`.
- On the `Project`, set `metadata.labels` as a map. A single line such as `labels: ex280.lab/managed=true` is a string, and OpenShift stores it that way without turning it into a label.

```yaml
  metadata:
    name: ${PROJECT_NAME}
    labels:
      ex280.lab/managed: "true"
```
- Add a `ResourceQuota` named `ex280-default-quota` in `${PROJECT_NAME}` with pods `20`, requests.cpu `2`, requests.memory `4Gi`, limits.cpu `4`, limits.memory `8Gi`.
- Add a `LimitRange` named `ex280-default-limits` in `${PROJECT_NAME}`, type `Container`, with the same max, min, default, and defaultRequest as `ex280-shop-limits`. New projects then size containers the same way the shop project does.
- Do not put `ex280.lab/quota-group` on this template. That label belongs only on `ex280-shop`, which is the next step.

Apply the edited file, then point the cluster at the new name:

```bash
oc apply -f project-request.yaml
oc patch project.config.openshift.io cluster --type=merge \
  -p '{"spec":{"projectRequestTemplate":{"name":"ex280-project-request"}}}'
```

`oc new-project` now creates every new project from `ex280-project-request`. OpenShift substitutes the five `PROJECT_*` parameters. Task 15 clears the pointer. The answer-key file [03-self-service.yaml](03-self-service.yaml) is that edited template plus the shop quota, the limit range, and the cluster quota.

## 4. Add a cluster quota for the developers' projects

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

Leave that label off the project template from step 3. The template runs for every new project on the cluster, and this quota should cover only the developers' projects.

## Check

```bash
oc get resourcequota,limitrange -n ex280-shop
oc get template ex280-project-request -n openshift-config
oc get clusterresourcequota ex280-developers-quota
./verify/check.sh 03
```
