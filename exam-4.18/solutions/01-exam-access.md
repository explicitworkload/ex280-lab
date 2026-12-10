# 01 — Exam login versus this sandbox

There is no apply script.

The diagram has three places:

1. **Exam base machine.** This is the desktop you sit at. Its terminal is not yet on the cluster.
2. **Workbench.** `ssh ocpadm@workbench`. The password is printed on the exam setup page for that delivery. It is not a cluster password and it is not stored here.
3. **Cluster.** On the workbench, `cat` the kubeadmin password file in the workbench user's home, then `oc login -u kubeadmin` to the API URL written on that same page. The apps wildcard and the 4.18 documentation URL are printed next to it. The node in the diagram is `master01`.

After that login, `oc whoami` is `kubeadmin` and the kubeconfig on the workbench is the one you edit for the rest of the sitting.

This repository is already logged in. `cluster.env` names the admin context and the API. `./exam-4.18/verify/check.sh` passes that context on every `oc` call. Do not run `oc login` in the admin shell. A login without `--kubeconfig` pointing at a throwaway file replaces the admin context.

Do not delete `secret/kubeadmin` in `kube-system`. The parent lab's admin is the `rhbk` user. The exam can ask you to remove `kubeadmin` because that cluster is thrown away after the sitting.

```bash
oc whoami
oc whoami --show-server
./exam-4.18/verify/check.sh 01
```

The server must be the `API` value in `cluster.env`, not `https://api.ocp4.example.com:6443`.
