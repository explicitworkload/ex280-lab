# 15 — Project request template

## Scenario

Make new projects come from a template that still grants admin to the requesting user and adds a small limit range. Remember the previous cluster default so task 25 can put it back.

## Constraints

- Template `e418-project-request` in `openshift-config`.
- Parameters include `PROJECT_NAME`, `PROJECT_DISPLAYNAME`, `PROJECT_DESCRIPTION`, `PROJECT_ADMIN_USER`, and `PROJECT_REQUESTING_USER`.
- The template creates the Project, a RoleBinding that gives `${PROJECT_ADMIN_USER}` the `admin` role, and a LimitRange.
- `project.config.openshift.io/cluster` field `spec.projectRequestTemplate.name` is `e418-project-request`.
- If that field already named another template, such as `ex280-project-request`, the solution records the old name before replacing it.

## Done when

- The template is the cluster project request template and still binds the project admin.

## Grade

```bash
./exam-4.18/verify/check.sh 15
```

Answer key, after you try: [solutions/15-template.md](../solutions/15-template.md) and [solutions/15-template.sh](../solutions/15-template.sh).
