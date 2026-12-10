#!/usr/bin/env python3
"""Read-only grader for the exam-4.18 drills. It does not create or patch objects."""

from __future__ import annotations

import base64
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EXAM = Path(__file__).resolve().parent.parent
LAB = EXAM.parent
ENV_PATH = LAB / "cluster.env"
DEFAULT_GROUPS = {"system:authenticated", "system:authenticated:oauth"}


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


def subjects(binding: str) -> list[dict]:
    item = get_named("clusterrolebinding", binding)
    return list((item or {}).get("subjects") or [])


def has_subject(binding: str, kind: str, name: str) -> bool:
    return any(item.get("kind") == kind and item.get("name") == name for item in subjects(binding))


def has_cluster_role(role: str, kind: str, name: str) -> bool:
    """True when any ClusterRoleBinding for this role has the subject.

    oc 4.22 leaves the bootstrap cluster-admin binding alone when it is
    autoupdate=true, and creates cluster-admin-1 for the added user.
    """
    data = oc_json(["clusterrolebinding"]) or {}
    for item in data.get("items") or []:
        ref = item.get("roleRef") or {}
        if ref.get("kind") not in (None, "ClusterRole") or ref.get("name") != role:
            continue
        for subject in item.get("subjects") or []:
            if subject.get("kind") == kind and subject.get("name") == name:
                return True
    return False


def self_provisioner_groups() -> set[str] | None:
    """Group subjects on the binding. None when the binding itself is absent."""
    item = get_named("clusterrolebinding", "self-provisioner")
    if item is None:
        return None
    return {subject.get("name") for subject in item.get("subjects") or [] if subject.get("kind") == "Group"}


def self_provisioner_left_alone() -> bool:
    """True when nobody pinned the binding off, and any remaining groups are the defaults.

    This sandbox may not have a self-provisioner binding at all. Do not treat that
    as a failure, and do not require the lab to create the authenticated group.
    """
    item = get_named("clusterrolebinding", "self-provisioner")
    if item is None:
        return True
    annotations = (item.get("metadata") or {}).get("annotations") or {}
    if annotations.get("rbac.authorization.kubernetes.io/autoupdate") == "false":
        return False
    groups = self_provisioner_groups() or set()
    return not groups or bool(groups & DEFAULT_GROUPS)


def user_groups(user: str) -> list[str]:
    found = []
    data = oc_json(["groups"])
    for item in (data or {}).get("items") or []:
        if user in (item.get("users") or []):
            found.append(item["metadata"]["name"])
    return sorted(found)


def can_i(verb: str, resource: str, namespace: str | None = None, as_user: str | None = None) -> bool:
    cmd = ["oc", "--context", CTX, "auth", "can-i", verb, resource]
    if namespace:
        cmd.extend(["-n", namespace])
    if as_user:
        cmd.append(f"--as={as_user}")
        for group in user_groups(as_user):
            cmd.append(f"--as-group={group}")
    result = run(cmd)
    return result.stdout.strip().lower().startswith("yes")


def deployment_ready(namespace: str, name: str) -> bool:
    dep = get_named("deployment", name, namespace)
    if not dep:
        return False
    replicas = int((dep.get("spec") or {}).get("replicas") or 1)
    status = dep.get("status") or {}
    ready = int(status.get("readyReplicas") or 0)
    available = int(status.get("availableReplicas") or 0)
    return ready >= replicas and available >= replicas and replicas >= 1


def tcp_open(namespace: str, deploy: str, host: str) -> bool:
    result = run(
        [
            "oc",
            "--context",
            CTX,
            "exec",
            "-n",
            namespace,
            f"deploy/{deploy}",
            "--",
            "/bin/bash",
            "-c",
            f"timeout 5 /bin/bash -c 'echo >/dev/tcp/{host}/8080'",
        ],
        timeout=40,
    )
    return result.returncode == 0


def check_safety() -> None:
    G.section("safety")
    result = run(["oc", "--context", CTX, "whoami"])
    G.check(result.returncode == 0 and result.stdout.strip() == "admin", "current context user is admin")
    G.check(self_provisioner_left_alone(), "self-provisioner was not pinned off or reduced to a custom group")


def check_01() -> None:
    G.section("01 exam access")
    result = run(["oc", "--context", CTX, "whoami", "--show-server"])
    server = result.stdout.strip().rstrip("/")
    expected = ENV["API"].rstrip("/")
    G.check(result.returncode == 0 and server == expected, "oc is pointed at the sandbox API", server or "whoami failed")


def check_03() -> None:
    G.section("03 cluster rbac")
    ops = get_named("user", "e418-ops") is not None
    builder = get_named("user", "e418-builder") is not None
    guest = get_named("user", "e418-guest") is not None
    G.check(ops and has_cluster_role("cluster-admin", "User", "e418-ops"), "e418-ops is bound to cluster-admin")
    G.check(ops and can_i("get", "nodes", as_user="e418-ops"), "e418-ops can get nodes")
    G.check(
        builder and has_cluster_role("self-provisioner", "User", "e418-builder"),
        "e418-builder is bound to self-provisioner",
    )
    G.check(
        builder and can_i("create", "projectrequests.project.openshift.io", as_user="e418-builder"),
        "e418-builder can create projectrequests",
    )
    G.check(builder and not can_i("get", "nodes", as_user="e418-builder"), "e418-builder cannot get nodes")
    G.check(guest and not can_i("get", "nodes", as_user="e418-guest"), "e418-guest cannot get nodes")
    G.check(
        guest and not can_i("create", "projectrequests.project.openshift.io", as_user="e418-guest"),
        "e418-guest cannot create projectrequests",
    )
    G.check(self_provisioner_left_alone(), "self-provisioner was not pinned off or reduced to a custom group")


def group_has(group: str, user: str) -> bool:
    item = get_named("group", group)
    return user in ((item or {}).get("users") or [])


def binding_has(namespace: str, role: str, group: str) -> bool:
    data = oc_json(["rolebinding", "-n", namespace])
    for binding in (data or {}).get("items") or []:
        if ((binding.get("roleRef") or {}).get("name")) != role:
            continue
        for subject in binding.get("subjects") or []:
            if subject.get("kind") == "Group" and subject.get("name") == group:
                return True
    return False


def check_05() -> None:
    G.section("05 groups")
    G.check(get_named("project", "e418-front") is not None or get_named("namespace", "e418-front") is not None, "project e418-front exists")
    G.check(get_named("project", "e418-back") is not None or get_named("namespace", "e418-back") is not None, "project e418-back exists")
    guest_dev = group_has("e418-developers", "e418-guest")
    lead = group_has("e418-leads", "e418-builder")
    G.check(guest_dev, "group e418-developers contains e418-guest")
    G.check(lead, "group e418-leads contains e418-builder")
    front_edit = binding_has("e418-front", "edit", "e418-developers")
    G.check(front_edit, "e418-developers has edit on e418-front")
    G.check(front_edit and not binding_has("e418-back", "edit", "e418-developers"), "e418-developers has no edit on e418-back")
    G.check(binding_has("e418-front", "admin", "e418-leads") and binding_has("e418-back", "admin", "e418-leads"), "e418-leads has admin on both projects")
    G.check(guest_dev and can_i("get", "pods", "e418-front", "e418-guest"), "e418-guest can get pods in e418-front")
    G.check(guest_dev and not can_i("get", "pods", "e418-back", "e418-guest"), "e418-guest cannot get pods in e418-back")
    G.check(guest_dev and not can_i("create", "rolebindings", "e418-front", "e418-guest"), "e418-guest cannot create rolebindings in e418-front")
    G.check(lead and can_i("create", "rolebindings", "e418-front", "e418-builder"), "e418-builder can create rolebindings in e418-front")
    G.check(lead and can_i("create", "rolebindings", "e418-back", "e418-builder"), "e418-builder can create rolebindings in e418-back")
    G.check(lead and not can_i("get", "nodes", as_user="e418-builder"), "e418-builder is still not cluster-admin")


def policy_matches(policy: dict | None) -> bool:
    spec = (policy or {}).get("spec") or {}
    if (spec.get("podSelector") or {}).get("matchLabels", {}).get("app") != "e418-api":
        return False
    if "Ingress" not in (spec.get("policyTypes") or []):
        return False
    for rule in spec.get("ingress") or []:
        ports = rule.get("ports") or []
        port_ok = any(item.get("port") in (8080, "8080") and item.get("protocol", "TCP") == "TCP" for item in ports)
        for source in rule.get("from") or []:
            ns = ((source.get("namespaceSelector") or {}).get("matchLabels") or {}).get("e418.lab/net")
            pod = ((source.get("podSelector") or {}).get("matchLabels") or {}).get("access")
            if ns == "client" and pod == "allow" and port_ok and "namespaceSelector" in source and "podSelector" in source:
                return True
    return False


def check_11() -> None:
    G.section("11 network policy")
    client_ns = get_named("namespace", "e418-client")
    label = ((client_ns or {}).get("metadata") or {}).get("labels") or {}
    G.check(label.get("e418.lab/net") == "client", "namespace e418-client is labeled for the policy")
    G.check(policy_matches(get_named("networkpolicy", "e418-api-allow", "e418-api")), "networkpolicy allows the labeled client namespace on TCP 8080")
    api_ready = deployment_ready("e418-api", "e418-api")
    allow_ready = deployment_ready("e418-client", "e418-client-allow")
    deny_ready = deployment_ready("e418-client", "e418-client-deny")
    host = "e418-api.e418-api.svc"
    G.check(api_ready and allow_ready and tcp_open("e418-client", "e418-client-allow", host), "allow client can open TCP 8080")
    G.check(deny_ready and not tcp_open("e418-client", "e418-client-deny", host), "deny client cannot open TCP 8080")


def check_25() -> None:
    G.section("25 cleanup")
    for name in ("e418-ops", "e418-builder", "e418-guest"):
        G.check(get_named("user", name) is None, f"user {name} is absent")
    for name in ("e418-developers", "e418-leads"):
        G.check(get_named("group", name) is None, f"group {name} is absent")
    for name in ("e418-front", "e418-back", "e418-api", "e418-client", "e418-app", "e418-secure", "e418-jobs", "e418-operators", "e418-helm", "e418-probes", "e418-scale", "e418-release", "e418-images", "e418-data", "e418-place"):
        G.check(get_named("namespace", name) is None, f"namespace {name} is absent")
    oauth = get_named("oauth", "cluster")
    providers = ((oauth or {}).get("spec") or {}).get("identityProviders") or []
    G.check(not any(item.get("name") == "e418-htpasswd" for item in providers), "provider e418-htpasswd is absent")
    G.check(get_named("secret", "e418-htpasswd", "openshift-config") is None, "secret e418-htpasswd is absent")
    G.check(get_named("template", "e418-project-request", "openshift-config") is None, "template e418-project-request is absent")
    project_config = get_named("project.config.openshift.io", "cluster")
    current = ((project_config or {}).get("spec") or {}).get("projectRequestTemplate") or {}
    G.check(current.get("name") != "e418-project-request", "project request template is not e418-project-request")
    G.check(not has_cluster_role("cluster-admin", "User", "e418-ops"), "e418-ops is not a cluster-admin subject")
    G.check(not has_cluster_role("self-provisioner", "User", "e418-builder"), "e418-builder is not a self-provisioner subject")
    G.check(
        not has_subject("system:openshift:scc:anyuid", "User", "system:serviceaccount:e418-secure:e418-worker"),
        "e418-worker is not granted anyuid",
    )
    G.check(self_provisioner_left_alone(), "self-provisioner was not pinned off or reduced to a custom group")


def htpasswd_text() -> str | None:
    secret = get_named("secret", "e418-htpasswd", "openshift-config")
    encoded = ((secret or {}).get("data") or {}).get("htpasswd")
    if not encoded:
        return None
    return base64.b64decode(encoded).decode()


def password_matches(text: str, user: str, password: str) -> bool:
    with tempfile.NamedTemporaryFile("w") as handle:
        handle.write(text)
        handle.flush()
        proc = subprocess.run(["htpasswd", "-vb", handle.name, user, password], capture_output=True, text=True, timeout=20)
    return proc.returncode == 0


def check_preserved_admin_provider() -> None:
    """HTPasswd task only. Empty PRESERVE_IDP means this cluster has no extra login to keep."""
    name = ENV.get("PRESERVE_IDP", "").strip()
    if not name:
        return
    oauth = get_named("oauth", "cluster")
    providers = ((oauth or {}).get("spec") or {}).get("identityProviders") or []
    item = next((entry for entry in providers if entry.get("name") == name), None)
    G.check(item is not None, f"identity provider {name} is still present")
    if not item:
        return
    issuer = ENV.get("RHBK_ISSUER", "").strip()
    client_id = ENV.get("RHBK_CLIENT_ID", "").strip()
    openid = item.get("openID") or {}
    if issuer:
        G.check(openid.get("issuer") == issuer, f"{name} issuer is unchanged")
    if client_id:
        G.check(openid.get("clientID") == client_id, f"{name} client ID is unchanged")


def check_02() -> None:
    G.section("02 htpasswd")
    check_preserved_admin_provider()
    oauth = get_named("oauth", "cluster")
    providers = ((oauth or {}).get("spec") or {}).get("identityProviders") or []
    provider = next((item for item in providers if item.get("name") == "e418-htpasswd"), None)
    G.check(provider is not None and provider.get("type") == "HTPasswd", "provider e418-htpasswd is HTPasswd")
    G.check((provider or {}).get("mappingMethod") == "claim", "provider mapping method is claim")
    file_data = (((provider or {}).get("htpasswd") or {}).get("fileData") or {}).get("name")
    G.check(file_data == "e418-htpasswd", "provider fileData secret is e418-htpasswd", f"name={file_data}")
    text = htpasswd_text()
    users = {
        "e418-ops": "Ops-pass-1",
        "e418-builder": "Build-pass-1",
        "e418-guest": "Guest-pass-1",
    }
    G.check(text is not None, "secret e418-htpasswd has key htpasswd")
    if shutil.which("htpasswd") is None:
        G.check(False, "htpasswd command is installed for password checks")
        return
    if text is None:
        for user in users:
            G.check(False, f"{user} password matches")
            G.check(False, f"identity e418-htpasswd:{user} exists")
        return
    for user, password in users.items():
        hashed = ""
        for line in text.splitlines():
            if line.startswith(user + ":"):
                hashed = line.split(":", 1)[1]
        bcrypt = hashed.startswith(("$2y$", "$2a$", "$2b$"))
        matched = bcrypt and password_matches(text, user, password)
        G.check(matched, f"{user} password matches")
        G.check(get_named("identity", f"e418-htpasswd:{user}") is not None, f"identity e418-htpasswd:{user} exists")


def check_04() -> None:
    G.section("04 project rbac")
    present = get_named("namespace", "e418-app") is not None
    G.check(present, "project e418-app exists")
    data = oc_json(["rolebinding", "-n", "e418-app"]) or {}
    def user_role(role: str, user: str) -> bool:
        for binding in data.get("items") or []:
            if ((binding.get("roleRef") or {}).get("name")) != role:
                continue
            for subject in binding.get("subjects") or []:
                if subject.get("kind") == "User" and subject.get("name") == user:
                    return True
        return False
    guest = user_role("view", "e418-guest")
    builder = user_role("edit", "e418-builder")
    G.check(guest, "e418-guest has view on e418-app")
    G.check(builder, "e418-builder has edit on e418-app")
    G.check(guest and can_i("get", "pods", "e418-app", "e418-guest"), "e418-guest can get pods in e418-app")
    G.check(guest and not can_i("create", "deployments", "e418-app", "e418-guest"), "e418-guest cannot create deployments in e418-app")
    G.check(builder and can_i("create", "deployments", "e418-app", "e418-builder"), "e418-builder can create deployments in e418-app")
    G.check(builder and not can_i("create", "rolebindings", "e418-app", "e418-builder"), "e418-builder cannot create rolebindings in e418-app")


def check_06() -> None:
    G.section("06 quotas")
    quota = get_named("resourcequota", "e418-app-quota", "e418-app")
    hard = ((quota or {}).get("spec") or {}).get("hard") or {}
    G.check(
        hard.get("pods") in ("8", 8)
        and str(hard.get("requests.cpu")) in ("1", "1000m")
        and str(hard.get("requests.memory")) in ("1Gi", "1024Mi")
        and str(hard.get("limits.cpu")) in ("2", "2000m")
        and str(hard.get("limits.memory")) in ("2Gi", "2048Mi"),
        "resourcequota e418-app-quota has the app limits",
        str(hard),
    )
    limit = get_named("limitrange", "e418-app-limits", "e418-app")
    container = None
    for item in ((limit or {}).get("spec") or {}).get("limits") or []:
        if item.get("type") == "Container":
            container = item
    max_cpu = ((container or {}).get("max") or {}).get("cpu")
    max_mem = ((container or {}).get("max") or {}).get("memory")
    min_cpu = ((container or {}).get("min") or {}).get("cpu")
    default_cpu = ((container or {}).get("default") or {}).get("cpu")
    default_req = ((container or {}).get("defaultRequest") or {}).get("cpu")
    G.check(
        container is not None
        and str(max_cpu) == "500m"
        and str(max_mem) in ("512Mi", "512M")
        and str(min_cpu) == "10m"
        and str(default_cpu) == "200m"
        and str(default_req) == "50m",
        "limitrange e418-app-limits sets container defaults and bounds",
    )


def check_07() -> None:
    G.section("07 route")
    route = get_named("route", "e418-hello", "e418-app")
    spec = (route or {}).get("spec") or {}
    tls = spec.get("tls") or {}
    host = spec.get("host") or ""
    admitted = False
    for ingress in ((route or {}).get("status") or {}).get("ingress") or []:
        for condition in ingress.get("conditions") or []:
            if condition.get("type") == "Admitted" and condition.get("status") == "True":
                admitted = True
    expected = f"e418-hello.{ENV['APPS_DOMAIN']}"
    G.check(host == expected and tls.get("termination") == "edge" and bool(tls.get("certificate")), "route e418-hello is edge TLS for the apps domain", host)
    G.check(admitted and ((spec.get("to") or {}).get("name") == "e418-hello"), "route e418-hello is admitted to service e418-hello")


def secret_env(dep: dict | None) -> bool:
    if not dep:
        return False
    for container in dep["spec"]["template"]["spec"]["containers"]:
        if container.get("name") != "hello":
            continue
        for item in container.get("env") or []:
            if item.get("name") != "DB_PASSWORD":
                continue
            ref = (item.get("valueFrom") or {}).get("secretKeyRef") or {}
            if ref.get("name") == "e418-db" and ref.get("key") == "DB_PASSWORD" and "value" not in item:
                return True
    return False


def check_08() -> None:
    G.section("08 secret")
    secret = get_named("secret", "e418-db", "e418-app")
    encoded = ((secret or {}).get("data") or {}).get("DB_PASSWORD")
    value = base64.b64decode(encoded).decode() if encoded else ""
    G.check(value == "e418-db-pass", "secret e418-db key DB_PASSWORD is e418-db-pass")
    G.check(secret_env(get_named("deployment", "e418-hello", "e418-app")), "deployment e418-hello reads DB_PASSWORD from the secret")


def check_09() -> None:
    G.section("09 service account")
    ready = deployment_ready("e418-secure", "e418-worker")
    dep = get_named("deployment", "e418-worker", "e418-secure")
    pod_spec = (((dep or {}).get("spec") or {}).get("template") or {}).get("spec") or {}
    uid = (pod_spec.get("securityContext") or {}).get("runAsUser")
    if uid is None:
        for container in pod_spec.get("containers") or []:
            uid = (container.get("securityContext") or {}).get("runAsUser")
    sa_user = "system:serviceaccount:e418-secure:e418-worker"
    G.check(get_named("serviceaccount", "e418-worker", "e418-secure") is not None, "serviceaccount e418-worker exists")
    G.check(ready and pod_spec.get("serviceAccountName") == "e418-worker" and uid == 1000, "deployment e418-worker runs as uid 1000", f"uid={uid}")
    G.check(can_i("get", "pods", "e418-secure", sa_user), "service account can get pods")
    G.check(get_named("serviceaccount", "e418-worker", "e418-secure") is not None and not can_i("delete", "pods", "e418-secure", sa_user), "service account cannot delete pods")
    G.check(can_i("use", "securitycontextconstraints/anyuid", as_user=sa_user), "service account can use SCC anyuid")


def check_10() -> None:
    G.section("10 deploy")
    dep = get_named("deployment", "e418-hello", "e418-app")
    replicas = int(((dep or {}).get("spec") or {}).get("replicas") or 0)
    ready, _ = (deployment_ready("e418-app", "e418-hello"), dep)
    image = ""
    if dep:
        for container in dep["spec"]["template"]["spec"]["containers"]:
            if container.get("name") == "hello":
                image = container.get("image") or ""
    service = get_named("service", "e418-hello", "e418-app")
    port = (((service or {}).get("spec") or {}).get("ports") or [{}])[0].get("port")
    G.check(ready and replicas == 2 and "origin-hello-openshift" in image, "deployment e418-hello has 2 ready replicas", f"replicas={replicas} image={image}")
    G.check(port == 8080, "service e418-hello publishes port 8080", str(port))


def check_12() -> None:
    G.section("12 operator")
    G.check(get_named("namespace", "e418-operators") is not None, "namespace e418-operators exists")
    group = get_named("operatorgroup", "e418-operators", "e418-operators")
    targets = ((group or {}).get("spec") or {}).get("targetNamespaces") or []
    G.check(targets == ["e418-operators"], "operatorgroup targets only e418-operators", str(targets))
    sub = get_named("subscription", "grafana-operator", "e418-operators")
    spec = (sub or {}).get("spec") or {}
    G.check(
        spec.get("channel") == "v5"
        and spec.get("source") == "community-operators"
        and spec.get("sourceNamespace") == "openshift-marketplace"
        and spec.get("name") == "grafana-operator",
        "subscription grafana-operator uses community-operators channel v5",
        f"channel={spec.get('channel')} source={spec.get('source')}",
    )


def check_12_installed() -> None:
    G.section("12 installed")
    phase = None
    for item in (oc_json(["csv", "-n", "e418-operators"]) or {}).get("items") or []:
        if item["metadata"]["name"].startswith("grafana-operator"):
            phase = (item.get("status") or {}).get("phase")
            if phase == "Succeeded":
                break
    G.check(phase == "Succeeded", "grafana-operator CSV is Succeeded", f"phase={phase}")


def check_13() -> None:
    G.section("13 cronjob")
    cron = get_named("cronjob", "e418-tick", "e418-jobs")
    spec = (cron or {}).get("spec") or {}
    container = ((((spec.get("jobTemplate") or {}).get("spec") or {}).get("template") or {}).get("spec") or {})
    image = ""
    for item in container.get("containers") or []:
        if item.get("name") == "tick":
            image = item.get("image") or ""
    G.check(spec.get("schedule") == "*/5 * * * *", "cronjob e418-tick schedule is */5 * * * *", str(spec.get("schedule")))
    G.check(spec.get("successfulJobsHistoryLimit") == 2 and image.startswith("registry.access.redhat.com/ubi9/ubi"), "cronjob keeps two successes and uses ubi9", image)


def check_14() -> None:
    G.section("14 helm")
    dep = get_named("deployment", "e418-web", "e418-helm")
    labels = ((dep or {}).get("metadata") or {}).get("labels") or {}
    replicas = int(((dep or {}).get("spec") or {}).get("replicas") or 0)
    G.check(deployment_ready("e418-helm", "e418-web") and replicas == 1, "deployment e418-web has 1 ready replica", f"replicas={replicas}")
    G.check(str(labels.get("helm.sh/chart", "")).startswith("e418-web-"), "deployment is labeled with the e418-web chart", str(labels.get("helm.sh/chart")))


def check_15() -> None:
    G.section("15 template")
    template = get_named("template", "e418-project-request", "openshift-config")
    names = {item.get("name") for item in (template or {}).get("parameters") or []}
    required = {"PROJECT_NAME", "PROJECT_DISPLAYNAME", "PROJECT_DESCRIPTION", "PROJECT_ADMIN_USER", "PROJECT_REQUESTING_USER"}
    objects = (template or {}).get("objects") or []
    has_project = any(item.get("kind") == "Project" for item in objects)
    binds_admin = False
    for item in objects:
        if item.get("kind") != "RoleBinding":
            continue
        if ((item.get("roleRef") or {}).get("name")) != "admin":
            continue
        for subject in item.get("subjects") or []:
            if subject.get("name") == "${PROJECT_ADMIN_USER}":
                binds_admin = True
    project_config = get_named("project.config.openshift.io", "cluster")
    current = (((project_config or {}).get("spec") or {}).get("projectRequestTemplate") or {}).get("name")
    G.check(required <= names and has_project and binds_admin, "template e418-project-request creates a project and binds its admin")
    G.check(current == "e418-project-request", "cluster project request template is e418-project-request", str(current))


def named_container(dep: dict | None, name: str = "hello") -> dict:
    if not dep:
        return {}
    containers = (((dep.get("spec") or {}).get("template") or {}).get("spec") or {}).get("containers") or []
    for item in containers:
        if item.get("name") == name:
            return item
    return containers[0] if containers else {}


def probe_port(probe: dict) -> bool:
    port = (probe.get("httpGet") or {}).get("port")
    return port in (8080, "8080", "http")


def probe_fields(probe: dict | None, delay: int, timeout: int, period: int) -> bool:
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


def items(kind: str, namespace: str, selector: str | None = None) -> list[dict]:
    args = [kind, "-n", namespace]
    if selector:
        args.extend(["-l", selector])
    data = oc_json(args)
    return list((data or {}).get("items") or [])


def lab_taint(key: str) -> list[str]:
    found = []
    for node in (oc_json(["nodes"]) or {}).get("items") or []:
        for taint in (node.get("spec") or {}).get("taints") or []:
            if taint.get("key") == key:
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
    return conditions.get("Available") == "True" and conditions.get("Progressing") == "False", detail


def check_17() -> None:
    G.section("17 probes (4.14)")
    dep = get_named("deployment", "e418-probe", "e418-probes")
    ctr = named_container(dep)
    G.check(deployment_ready("e418-probes", "e418-probe"), "deployment e418-probe is available")
    G.check(probe_fields(ctr.get("livenessProbe"), 5, 2, 10), "liveness probe matches the task")
    G.check(probe_fields(ctr.get("readinessProbe"), 2, 1, 5), "readiness probe matches the task")


def check_18() -> None:
    G.section("18 scale hpa (4.14)")
    dep = get_named("deployment", "e418-scale", "e418-scale")
    requests = ((named_container(dep).get("resources") or {}).get("requests") or {})
    replicas = int(((dep or {}).get("spec") or {}).get("replicas") or 0)
    G.check(deployment_ready("e418-scale", "e418-scale") and replicas >= 2, "deployment e418-scale has at least 2 ready replicas", f"replicas={replicas}")
    G.check(requests.get("cpu") == "50m" and requests.get("memory") == "128Mi", "container requests are 50m and 128Mi", str(requests))
    hpa = get_named("hpa", "e418-scale", "e418-scale")
    spec = (hpa or {}).get("spec") or {}
    G.check(
        spec.get("minReplicas") == 2 and spec.get("maxReplicas") == 3 and hpa_cpu(hpa) == 60,
        "hpa e418-scale is min 2, max 3, cpu 60%",
        f"min={spec.get('minReplicas')} max={spec.get('maxReplicas')} cpu={hpa_cpu(hpa)}",
    )


def check_19() -> None:
    G.section("19 rollback (4.14)")
    dep = get_named("deployment", "e418-roll", "e418-release")
    image = named_container(dep).get("image", "")
    sets = items("replicaset", "e418-release", "app=e418-roll")
    good = "origin-hello-openshift" in image and "e418-missing-tag" not in image
    G.check(deployment_ready("e418-release", "e418-roll") and good, "deployment e418-roll is available on the hello image", image or "missing")
    G.check(len(sets) >= 2, "rollback left more than one replica set", f"count={len(sets)}")


def check_20() -> None:
    G.section("20 imagestream (4.14)")
    stream = get_named("imagestream", "e418-hello", "e418-images")
    referenced = False
    for tag in ((stream or {}).get("status") or {}).get("tags") or []:
        if tag.get("tag") != "latest":
            continue
        for item in tag.get("items") or []:
            if "origin-hello-openshift" in (item.get("dockerImageReference") or ""):
                referenced = True
    G.check(referenced, "imagestream e418-hello:latest points at origin-hello-openshift")
    dep = get_named("deployment", "e418-from-is", "e418-images")
    annotations = ((dep or {}).get("metadata") or {}).get("annotations") or {}
    template_annotations = ((((dep or {}).get("spec") or {}).get("template") or {}).get("metadata") or {}).get("annotations") or {}
    trigger = annotations.get("image.openshift.io/triggers") or template_annotations.get("image.openshift.io/triggers") or ""
    G.check(deployment_ready("e418-images", "e418-from-is"), "deployment e418-from-is is available")
    G.check("e418-hello:latest" in trigger, "image change trigger tracks e418-hello:latest")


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


def mounted_claim(dep: dict | None, path: str) -> str:
    if not dep:
        return ""
    volumes = {
        item.get("name"): item
        for item in ((((dep.get("spec") or {}).get("template") or {}).get("spec") or {}).get("volumes") or [])
    }
    for mount in named_container(dep).get("volumeMounts") or []:
        if mount.get("mountPath") != path:
            continue
        claim = (volumes.get(mount.get("name")) or {}).get("persistentVolumeClaim") or {}
        return claim.get("claimName") or ""
    return ""


def check_21() -> None:
    G.section("21 storage (4.14)")
    claim = get_named("pvc", "e418-web", "e418-data")
    dep = get_named("deployment", "e418-web", "e418-data")
    G.check(claim_ok(claim), "pvc e418-web is a bound 1Gi RWO gp3-csi claim", ((claim or {}).get("status") or {}).get("phase"))
    G.check(deployment_ready("e418-data", "e418-web") and mounted_claim(dep, "/data") == "e418-web", "deployment e418-web mounts e418-web at /data")


def check_22() -> None:
    G.section("22 statefulset (4.14)")
    service = get_named("service", "e418-db", "e418-data")
    spec = (service or {}).get("spec") or {}
    G.check(spec.get("clusterIP") == "None", "service e418-db is headless")
    sts = get_named("statefulset", "e418-db", "e418-data")
    ready = int(((sts or {}).get("status") or {}).get("readyReplicas") or 0)
    G.check(sts is not None and ready >= 1, "statefulset e418-db has a ready replica", f"ready={ready}")
    claim = get_named("pvc", "data-e418-db-0", "e418-data")
    G.check(claim_ok(claim), "pvc data-e418-db-0 is a bound 1Gi RWO gp3-csi claim", ((claim or {}).get("status") or {}).get("phase"))


def check_23() -> None:
    G.section("23 scheduling (4.14)")
    dep = get_named("deployment", "e418-place", "e418-place")
    tolerations = ((((dep or {}).get("spec") or {}).get("template") or {}).get("spec") or {}).get("tolerations") or []
    tolerated = any(
        item.get("key") == "e418.lab/schedule" and item.get("operator") == "Exists" and item.get("effect") == "NoSchedule"
        for item in tolerations
    )
    G.check(tolerated, "pod tolerates e418.lab/schedule NoSchedule")
    tainted = lab_taint("e418.lab/schedule")
    G.check(not tainted, "no node has taint e418.lab/schedule", ", ".join(tainted))
    pods = [item for item in items("pods", "e418-place", "app=e418-place") if (item.get("status") or {}).get("phase") == "Running"]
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
    G.check(deployment_ready("e418-place", "e418-place") and placed, "pod runs on a non-GPU worker", detail)


def check_24() -> None:
    G.section("24 cluster inspect (4.14)")
    ok, detail = version_stable()
    G.check(ok, "clusterversion is available and not progressing", detail)
    tainted = lab_taint("e418.lab/schedule")
    G.check(not tainted, "no node has taint e418.lab/schedule", ", ".join(tainted))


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
    "10": check_10,
    "11": check_11,
    "12": check_12,
    "12-installed": check_12_installed,
    "13": check_13,
    "14": check_14,
    "15": check_15,
    "17": check_17,
    "18": check_18,
    "19": check_19,
    "20": check_20,
    "21": check_21,
    "22": check_22,
    "23": check_23,
    "24": check_24,
    "25": check_25,
}


def main(argv: list[str]) -> int:
    if argv and argv[0] in ("-h", "--help"):
        print("usage: ./exam-4.18/verify/check.sh [safety|01|...|25|12-installed|all]")
        return 0
    requested = argv or ["all"]
    unknown = [item for item in requested if item not in CHECKS and item not in ("safety", "all")]
    if unknown:
        print("unknown task: " + ", ".join(unknown), file=sys.stderr)
        return 2
    check_safety()
    tasks = [item for item in CHECKS if item not in ("25", "12-installed")] if "all" in requested else [item for item in requested if item != "safety"]
    for task in tasks:
        CHECKS[task]()
    print(f"\n{G.passed} passed, {G.failed} failed")
    return 1 if G.failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
