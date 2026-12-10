# 10 — LoadBalancer service

Walkthrough for [10-loadbalancer.sh](10-loadbalancer.sh) and [10-loadbalancer.yaml](10-loadbalancer.yaml).

Routes publish HTTP. A `Service` of type `LoadBalancer` publishes a TCP port through the cloud provider. This sandbox is on AWS, so the Service creates an AWS load balancer. MetalLB is not installed and is not needed here.

## 1. Create the namespace without the lab project quota

```bash
oc create namespace ex280-tcp
```

A Namespace manifest skips the project request template from task 03. The load balancer endpoint and the application pod then are not capped by that template's quota.

## 2. Deployment and Service

`Deployment/ex280-tcp` runs `quay.io/openshift/origin-hello-openshift:latest` on port 8080 with label `app=ex280-tcp` and the same resource sizes as task 04.

`Service/ex280-tcp` is the part that matters for this task:

```yaml
spec:
  type: LoadBalancer
  selector:
    app: ex280-tcp
  ports:
  - name: http
    port: 8080
    targetPort: 8080
```

`type: LoadBalancer` asks the cloud controller for an external address. The selector sends that traffic to the hello pods. `port` is the port on the load balancer. `targetPort` is the port on the pod.

## 3. Wait for the application

```bash
oc apply -f solutions/10-loadbalancer.yaml
oc -n ex280-tcp rollout status deployment/ex280-tcp
oc -n ex280-tcp get service ex280-tcp
```

The grade checks that the service type is `LoadBalancer`. It does not require `status.loadBalancer.ingress`. That field stays empty until the cluster has a load-balancer implementation. On this sandbox, AWS fills it with an `elb.amazonaws.com` hostname. A cluster without one still passes.

Deleting this namespace, which task 15 does, also deletes the Service, and the cloud controller deletes the AWS load balancer.

## Check

```bash
./verify/check.sh 10
```
