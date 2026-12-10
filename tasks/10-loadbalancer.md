# 10 — LoadBalancer service

## Scenario

Expose a TCP hello app with a Service of type `LoadBalancer`. Leave MetalLB uninstalled. An external address appears only when the cluster has a load-balancer implementation. The grade does not wait for that address.

## Constraints

- Namespace `ex280-tcp`.
- Deployment `ex280-tcp`, image `quay.io/openshift/origin-hello-openshift:latest`, port `8080`, label `app=ex280-tcp`, task 04 resource sizes. The deployment is available.
- Service `ex280-tcp`, type `LoadBalancer`, port `8080`, selector `app=ex280-tcp`.

## Done when

- The service type is `LoadBalancer` and the deployment is available.

## Grade

```bash
./verify/check.sh 10
```

Answer key, after you try: [solutions/10-loadbalancer.md](../solutions/10-loadbalancer.md) and [solutions/10-loadbalancer.sh](../solutions/10-loadbalancer.sh).
