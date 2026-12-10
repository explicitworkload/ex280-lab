# 04 — Project permissions

## Scenario

In project `e418-app`, let the guest look but not change workloads, and let the builder change workloads but not membership.

## Constraints

- Project `e418-app`.
- User `e418-guest` has `view` on that project.
- User `e418-builder` has `edit` on that project.
- These are User subjects, not the groups from task 05.
- Create the user records if task 02 has not logged them in yet.

`view` can get pods and cannot create deployments. `edit` can create deployments and cannot create role bindings.

## Done when

- `e418-guest` can get pods and cannot create deployments in `e418-app`.
- `e418-builder` can create deployments and cannot create role bindings there.

## Grade

```bash
./exam-4.18/verify/check.sh 04
```

Answer key, after you try: [solutions/04-project-rbac.md](../solutions/04-project-rbac.md) and [solutions/04-project-rbac.sh](../solutions/04-project-rbac.sh).
