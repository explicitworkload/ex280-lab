# 01 — Exam login versus this sandbox

## Scenario

Confirm you are on the sandbox in `cluster.env`, and be able to describe how a 4.18 sitting is entered. Do not log in to the classroom API and do not change kubeconfig.

## Constraints

- Stay on the context and API named in `cluster.env`.
- `oc whoami` is `admin` or `kubeadmin`.
- Do not SSH to a workbench and do not `oc login` as `kubeadmin` in this shell.
- If a task tells you to remove the kubeadmin user, first confirm that another account has `cluster-admin` and that you can log in as that account. Otherwise you lose access to the cluster for the rest of the exam.

On the exam diagram, the base machine SSHes to the workbench, the workbench password comes from the setup page, and the cluster password is read from a file on that workbench. That cluster is not this one.

## Done when

- You can point at which machine holds the kubeconfig on the exam, and the grader agrees this shell is the sandbox admin.

## Grade

```bash
./exam-4.18/verify/check.sh 01
```

Answer key, after you try: [solutions/01-exam-access.md](../solutions/01-exam-access.md). There is no apply script.
