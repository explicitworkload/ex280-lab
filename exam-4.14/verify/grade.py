#!/usr/bin/env python3
"""Read-only grader for the exam-4.14 drills. It does not create or patch objects."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

EXAM = Path(__file__).resolve().parent.parent
LAB = EXAM.parent
ENV_PATH = LAB / "cluster.env"


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        env[key] = value
    return env


ENV = load_env(ENV_PATH)
CTX = ENV["CLUSTER_CONTEXT"]
CACHE: dict[tuple[str, ...], dict | None] = {}
TAINT_KEY = "e414.lab/schedule"


class Grade:
    def __init__(self) -> None:
        self.passed = 0
        self.failed = 0

    def section(self, title: str) -> None:
        print(f"\n[{title}]")

    def check(self, ok: bool, message: str, detail: str = "") -> None:
        if ok:
            self.passed += 1
            print(f"  PASS  {message}")
            return
        self.failed += 1
        print(f"  FAIL  {message}")
        if detail:
            print(f"        {detail}")


G = Grade()


def run(cmd: list[str], timeout: int = 90) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def oc_json(args: list[str]) -> dict | None:
    key = tuple(args)
    if key not in CACHE:
        result = run(["oc", "--context", CTX, "get", *args, "-o", "json"])
        CACHE[key] = None if result.returncode != 0 else json.loads(result.stdout)
    return CACHE[key]


def get_named(kind: str, name: str, namespace: str | None = None) -> dict | None:
    args = [kind, name]
    if namespace:
        args.extend(["-n", namespace])
    return oc_json(args)


def get_items(kind: str, namespace: str | None = None, selector: str | None = None) -> list[dict]:
    args = [kind]
    if namespace:
        args.extend(["-n", namespace])
    if selector:
        args.extend(["-l", selector])
    data = oc_json(args)
    if not data:
        return []
    return list(data.get("items") or [])


def whoami() -> str:
    result = run(["oc", "--context", CTX, "whoami"])
    if result.returncode != 0:
        sys.stderr.write(result.stderr or "oc whoami failed\n")
        sys.exit(2)
    return result.stdout.strip()


def deployment_ready(namespace: str, name: str) -> tuple[bool, dict | None]:
    dep = get_named("deployment", name, namespace)
    if not dep:
        return False, None
    replicas = int((dep.get("spec") or {}).get("replicas") or 1)
    status = dep.get("status") or {}
    ready = int(status.get("readyReplicas") or 0)
    available = int(status.get("availableReplicas") or 0)
    return ready >= replicas and available >= replicas and replicas >= 1, dep


def container(obj: dict, name: str = "hello") -> dict:
    containers = obj["spec"]["template"]["spec"]["containers"]
    for item in containers:
        if item.get("name") == name:
            return item
    return containers[0]


def probe_port(probe: dict) -> bool:
    port = (probe.get("httpGet") or {}).get("port")
    return port in (8080, "8080", "http")


def probe_ok(probe: dict | None, delay: int, timeout: int, period: int) -> bool:
    if not probe:
        return False
    http = probe.get("httpGet") or {}
    return (
        http.get("path") == "/"
        and probe_port(probe)
        and probe.get("initialDelaySeconds") == delay
        and probe.get("timeoutSeconds") == timeout
        and probe.get("periodSeconds") == period
        and probe.get("failureThreshold") == 3
    )


def hpa_cpu(hpa: dict | None) -> int | None:
    spec = (hpa or {}).get("spec") or {}
    if spec.get("targetCPUUtilizationPercentage") is not None:
        return int(spec["targetCPUUtilizationPercentage"])
    for metric in spec.get("metrics") or []:
        resource = metric.get("resource") or {}
        if resource.get("name") != "cpu":
            continue
        target = resource.get("target") or {}
        if target.get("averageUtilization") is not None:
            return int(target["averageUtilization"])
    return None


def lab_taint() -> list[str]:
    found = []
    for node in get_items("nodes"):
        for taint in (node.get("spec") or {}).get("taints") or []:
            if taint.get("key") == TAINT_KEY:
                found.append(node["metadata"]["name"])
    return found


def version_stable() -> tuple[bool, str]:
    version = get_named("clusterversion", "version")
    conditions = {
        item.get("type"): item.get("status")
        for item in ((version or {}).get("status") or {}).get("conditions") or []
    }
    desired = ((version or {}).get("status") or {}).get("desired") or {}
    detail = f"desired={desired.get('version')} available={conditions.get('Available')} progressing={conditions.get('Progressing')}"
    ok = conditions.get("Available") == "True" and conditions.get("Progressing") == "False"
    return ok, detail


def check_safety() -> None:
    G.section("safety")
    G.check(whoami() == "admin", "current context user is admin")
    oauth = get_named("oauth", "cluster")
    providers = ((oauth or {}).get("spec") or {}).get("identityProviders") or []
    rhbk = next((item for item in providers if item.get("name") == ENV["PRESERVE_IDP"]), None)
    G.check(rhbk is not None and rhbk.get("type") == "OpenID", f"{ENV['PRESERVE_IDP']} OpenID provider is present")


def check_01() -> None:
    G.section("01 probes")
    ready, dep = deployment_ready("e414-probes", "e414-probe")
    ctr = container(dep) if dep else {}
    G.check(ready, "deployment e414-probe is available")
    G.check(probe_ok(ctr.get("livenessProbe"), 5, 2, 10), "liveness probe matches the task")
    G.check(probe_ok(ctr.get("readinessProbe"), 2, 1, 5), "readiness probe matches the task")


def check_02() -> None:
    G.section("02 scale hpa")
    ready, dep = deployment_ready("e414-scale", "e414-scale")
    ctr = container(dep) if dep else {}
    requests = ((ctr.get("resources") or {}).get("requests") or {})
    replicas = int(((dep or {}).get("spec") or {}).get("replicas") or 0)
    G.check(ready and replicas >= 2, "deployment e414-scale has at least 2 ready replicas", f"replicas={replicas}")
    G.check(requests.get("cpu") == "50m" and requests.get("memory") == "128Mi", "container requests are 50m and 128Mi", str(requests))
    hpa = get_named("hpa", "e414-scale", "e414-scale")
    spec = (hpa or {}).get("spec") or {}
    G.check(
        spec.get("minReplicas") == 2 and spec.get("maxReplicas") == 3 and hpa_cpu(hpa) == 60,
        "hpa e414-scale is min 2, max 3, cpu 60%",
        f"min={spec.get('minReplicas')} max={spec.get('maxReplicas')} cpu={hpa_cpu(hpa)}",
    )


def check_03() -> None:
    G.section("03 rollback")
    ready, dep = deployment_ready("e414-release", "e414-roll")
    image = container(dep).get("image", "") if dep else ""
    sets = get_items("replicaset", "e414-release", "app=e414-roll")
    good = "origin-hello-openshift" in image and "e414-missing-tag" not in image
    G.check(ready and good, "deployment e414-roll is available on the hello image", image or "missing")
    G.check(len(sets) >= 2, "rollback left more than one replica set", f"count={len(sets)}")


def check_04() -> None:
    G.section("04 imagestream")
    stream = get_named("imagestream", "e414-hello", "e414-images")
    referenced = False
    for tag in ((stream or {}).get("status") or {}).get("tags") or []:
        if tag.get("tag") != "latest":
            continue
        for item in tag.get("items") or []:
            if "origin-hello-openshift" in (item.get("dockerImageReference") or ""):
                referenced = True
    G.check(referenced, "imagestream e414-hello:latest points at origin-hello-openshift")
    ready, dep = deployment_ready("e414-images", "e414-from-is")
    annotations = ((dep or {}).get("metadata") or {}).get("annotations") or {}
    template_annotations = ((((dep or {}).get("spec") or {}).get("template") or {}).get("metadata") or {}).get("annotations") or {}
    trigger = annotations.get("image.openshift.io/triggers") or template_annotations.get("image.openshift.io/triggers") or ""
    G.check(ready, "deployment e414-from-is is available")
    G.check("e414-hello:latest" in trigger, "image change trigger tracks e414-hello:latest")


def mounted_claim(dep: dict | None, path: str) -> str:
    if not dep:
        return ""
    ctr = container(dep)
    volumes = {
        item.get("name"): item
        for item in (((dep.get("spec") or {}).get("template") or {}).get("spec") or {}).get("volumes") or []
    }
    for mount in ctr.get("volumeMounts") or []:
        if mount.get("mountPath") != path:
            continue
        claim = (volumes.get(mount.get("name")) or {}).get("persistentVolumeClaim") or {}
        return claim.get("claimName") or ""
    return ""


def claim_ok(claim: dict | None) -> bool:
    spec = (claim or {}).get("spec") or {}
    status = (claim or {}).get("status") or {}
    storage = ((spec.get("resources") or {}).get("requests") or {}).get("storage")
    return (
        status.get("phase") == "Bound"
        and spec.get("storageClassName") == "gp3-csi"
        and "ReadWriteOnce" in (spec.get("accessModes") or [])
        and storage in ("1Gi", "1024Mi")
    )


def check_05() -> None:
    G.section("05 storage")
    claim = get_named("pvc", "e414-web", "e414-data")
    ready, dep = deployment_ready("e414-data", "e414-web")
    G.check(claim_ok(claim), "pvc e414-web is a bound 1Gi RWO gp3-csi claim", ((claim or {}).get("status") or {}).get("phase"))
    G.check(ready and mounted_claim(dep, "/data") == "e414-web", "deployment e414-web mounts e414-web at /data")


def check_06() -> None:
    G.section("06 statefulset")
    service = get_named("service", "e414-db", "e414-data")
    spec = (service or {}).get("spec") or {}
    G.check(spec.get("clusterIP") == "None", "service e414-db is headless")
    sts = get_named("statefulset", "e414-db", "e414-data")
    ready = int(((sts or {}).get("status") or {}).get("readyReplicas") or 0)
    G.check(sts is not None and ready >= 1, "statefulset e414-db has a ready replica", f"ready={ready}")
    claim = get_named("pvc", "data-e414-db-0", "e414-data")
    G.check(claim_ok(claim), "pvc data-e414-db-0 is a bound 1Gi RWO gp3-csi claim", ((claim or {}).get("status") or {}).get("phase"))


def check_07() -> None:
    G.section("07 scheduling")
    ready, dep = deployment_ready("e414-place", "e414-place")
    tolerations = (((dep or {}).get("spec") or {}).get("template") or {}).get("spec", {}).get("tolerations") or []
    tolerated = any(
        item.get("key") == TAINT_KEY and item.get("operator") == "Exists" and item.get("effect") == "NoSchedule"
        for item in tolerations
    )
    G.check(tolerated, "pod tolerates e414.lab/schedule NoSchedule")
    tainted = lab_taint()
    G.check(not tainted, "no node has taint e414.lab/schedule", ", ".join(tainted))
    pods = [item for item in get_items("pods", "e414-place", "app=e414-place") if item.get("status", {}).get("phase") == "Running"]
    placed = False
    detail = "no running pod"
    if pods:
        node_name = (pods[0].get("spec") or {}).get("nodeName") or ""
        node = get_named("node", node_name) if node_name else None
        labels = ((node or {}).get("metadata") or {}).get("labels") or {}
        placed = (
            "node-role.kubernetes.io/worker" in labels
            and "node-role.kubernetes.io/control-plane" not in labels
            and "node-role.kubernetes.io/gpu" not in labels
        )
        detail = node_name
    G.check(ready and placed, "pod runs on a non-GPU worker", detail)


def check_08() -> None:
    G.section("08 cluster inspect")
    ok, detail = version_stable()
    G.check(ok, "clusterversion is available and not progressing", detail)
    tainted = lab_taint()
    G.check(not tainted, "no node has taint e414.lab/schedule", ", ".join(tainted))


def check_09() -> None:
    G.section("09 cleanup")
    namespaces = (
        "e414-probes",
        "e414-scale",
        "e414-release",
        "e414-images",
        "e414-data",
        "e414-place",
    )
    for name in namespaces:
        G.check(get_named("namespace", name) is None, f"namespace {name} is absent")
    ok, detail = version_stable()
    G.check(ok, "clusterversion is still available", detail)


CHECKS = {
    "01": check_01,
    "02": check_02,
    "03": check_03,
    "04": check_04,
    "05": check_05,
    "06": check_06,
    "07": check_07,
    "08": check_08,
    "09": check_09,
}


def main(argv: list[str]) -> int:
    if argv and argv[0] in ("-h", "--help"):
        print("usage: ./exam-4.14/verify/check.sh [safety|01|...|09|all]")
        return 0
    requested = argv or ["all"]
    unknown = [item for item in requested if item not in CHECKS and item not in ("safety", "all")]
    if unknown:
        print("unknown task: " + ", ".join(unknown), file=sys.stderr)
        return 2
    print(f"context user: {whoami()}")
    check_safety()
    tasks = [item for item in CHECKS if item != "09"] if "all" in requested else [item for item in requested if item != "safety"]
    for task in tasks:
        CHECKS[task]()
    print(f"\n{G.passed} passed, {G.failed} failed")
    return 1 if G.failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
