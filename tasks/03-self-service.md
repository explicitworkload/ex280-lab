# 03 — Quotas, limit ranges, and the project template

## Scenario

Cap the shop project, give it default container sizes, and make later projects inherit a label and a quota. Add a cluster quota that covers the developers' labeled projects.

## Constraints

- Project `ex280-shop` already exists from task 02.
- `ResourceQuota` `ex280-shop-quota` in `ex280-shop`:
  - `pods`: 10
  - `requests.cpu`: 2
  - `requests.memory`: 2Gi
  - `limits.cpu`: 4
  - `limits.memory`: 4Gi
- `LimitRange` `ex280-shop-limits` in `ex280-shop`, type `Container`:
  - max cpu `1`, memory `1Gi`
  - min cpu `10m`, memory `16Mi`
  - default cpu `200m`, memory `256Mi`
  - defaultRequest cpu `50m`, memory `64Mi`
- Create Template `ex280-project-request` in `openshift-config`. It is not on the cluster until you add it. Then set it as the cluster project request template (`project.config.openshift.io/cluster` field `spec.projectRequestTemplate.name`). OpenShift uses that one template for every new project.
- Build that Template from one of these, then edit the copy. Do not invent the Project and the admin binding from memory.
  - No project request template is set yet: `oc adm create-bootstrap-project-template -o yaml` prints the platform default. Save it and edit that file.
  - A template is already set: `oc get template <name> -n openshift-config -o yaml` loads that existing template. Save it under the new name `ex280-project-request`. Leave the template you copied from in place.
- The template still creates the `Project`, still binds `${PROJECT_ADMIN_USER}` to the `admin` role, and still declares parameters `PROJECT_NAME`, `PROJECT_DISPLAYNAME`, `PROJECT_DESCRIPTION`, `PROJECT_ADMIN_USER`, and `PROJECT_REQUESTING_USER`.
- The template labels the project `ex280.lab/managed=true` and creates `ResourceQuota` `ex280-default-quota` with pods `20`, requests.cpu `2`, requests.memory `4Gi`, limits.cpu `4`, limits.memory `8Gi`.
- The same template creates `LimitRange` `ex280-default-limits` in the new project, type `Container`, with the same max, min, default, and defaultRequest as `ex280-shop-limits`. Every new project then gives its containers those sizes. `metadata.labels` on the Project is a map, as in the task 03 walkthrough.
- `ClusterResourceQuota` `ex280-developers-quota` selects projects labeled `ex280.lab/quota-group=ex280-developers`. Hard limits: pods `20`, requests.cpu `4`, requests.memory `8Gi`, limits.cpu `8`, limits.memory `8Gi`.
- Put that label on `ex280-shop` only. Leave it off the project template so later unrelated projects stay outside this cluster quota.

## Done when

- The shop quota, shop limit range, template (including its quota and container limit range), project-request pointer, cluster quota, and shop label match the constraints.

## Grade

```bash
./verify/check.sh 03
```

Answer key, after you try: [solutions/03-self-service.md](../solutions/03-self-service.md) and [solutions/03-self-service.sh](../solutions/03-self-service.sh).
