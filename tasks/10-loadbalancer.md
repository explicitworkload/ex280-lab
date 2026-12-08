# 10 — LoadBalancer service

## Scenario

Expose a TCP hello app outside the cluster. This sandbox is on AWS, so `type: LoadBalancer` creates an AWS load balancer. Leave MetalLB uninstalled.

## Constraints

- Namespace `ex280-tcp`.
- Deployment `ex280-tcp`, image `quay.io/openshift/origin-hello-openshift:latest`, port `8080`, label `app=ex280-tcp`, task 04 resource sizes. The deployment is available.
- Service `ex280-tcp`, type `LoadBalancer`, port `8080`, selector `app=ex280-tcp`.

## Done when

- `status.loadBalancer.ingress` has a hostname or an IP. AWS can take a few minutes. Grade again when the address is there.

## Grade

```bash
./verify/check.sh 10
```

Answer key, after you try: [solutions/10-loadbalancer.md](../solutions/10-loadbalancer.md) and [solutions/10-loadbalancer.sh](../solutions/10-loadbalancer.sh).
