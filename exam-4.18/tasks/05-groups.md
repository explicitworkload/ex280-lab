# 05 — Two projects and two groups

## Scenario

Split access across `e418-front` and `e418-back`. Developers may edit only the front project. Leads administer both. Neither group is `cluster-admin`.

## Constraints

- Projects `e418-front` and `e418-back`.
- Group `e418-developers` contains `e418-guest` and has `edit` on `e418-front` only.
- Group `e418-leads` contains `e418-builder` and has `admin` on both projects.
- `e418-guest` is not granted `edit` or `admin` on `e418-back`.
- Create the user records if task 02 has not created them yet.

`oc auth can-i --as=<user>` does not load OpenShift groups. A real login does. Pass `--as-group` when you check by impersonation. The grader does that.

## Done when

- `e418-guest` can get pods in `e418-front` and cannot get pods in `e418-back`.
- `e418-guest` cannot create role bindings in `e418-front`.
- `e418-builder` can create role bindings in both projects and still cannot get nodes.

## Grade

```bash
./exam-4.18/verify/check.sh 05
```

Answer key, after you try: [solutions/05-groups.md](../solutions/05-groups.md) and [solutions/05-groups.sh](../solutions/05-groups.sh).
