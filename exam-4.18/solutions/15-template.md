# 15 — Project request template

Walkthrough for [15-template.sh](15-template.sh) and [15-template.yaml](15-template.yaml).

A project request template must still create the Project and bind `${PROJECT_ADMIN_USER}` to `admin`. The five `PROJECT_*` parameters are what the project request API fills in. This template also adds LimitRange `e418-default-limits`.

Setting `spec.projectRequestTemplate.name` changes the template for every new project on the cluster. The script writes the previous name to `exam-4.18/.previous-template` before it switches. Task 25 reads that file and restores it. That file is gitignored.

```bash
oc apply -f exam-4.18/solutions/15-template.yaml
oc patch project.config.openshift.io cluster --type=merge \
  -p '{"spec":{"projectRequestTemplate":{"name":"e418-project-request"}}}'
oc get project.config.openshift.io cluster -o jsonpath='{.spec.projectRequestTemplate.name}{"\n"}'
```

## Check

```bash
./exam-4.18/verify/check.sh 15
```
