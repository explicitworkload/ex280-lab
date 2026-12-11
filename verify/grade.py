#!/usr/bin/env python3
"""Read-only EX280 lab grader.

Uses oc get, oc auth can-i, and oc exec. It does not create or patch objects.
"""

from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT / "cluster.env"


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


def port_number(value: object) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return -1


def parse_cpu(value: object) -> float:
    text = str(value).strip()
    if text.endswith("m"):
        return float(text[:-1])
    return float(text) * 1000.0


def parse_mem(value: object) -> float:
    text = str(value).strip()
    units = (
        ("Ki", 1024),
        ("Mi", 1024**2),
        ("Gi", 1024**3),
        ("Ti", 1024**4),
        ("K", 1000),
        ("M", 1000**2),
        ("G", 1000**3),
        ("T", 1000**4),
    )
    for suffix, mult in units:
        if text.endswith(suffix):
            return float(text[: -len(suffix)]) * mult
    return float(text)


def qty_equal(actual: object, expected: object, kind: str) -> bool:
    if actual is None:
        return False
    parser = {"cpu": parse_cpu, "mem": parse_mem, "count": lambda v: float(v)}[kind]
    return abs(parser(actual) - parser(expected)) < 0.1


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
        if result.returncode != 0:
            CACHE[key] = None
        else:
            CACHE[key] = json.loads(result.stdout)
    return CACHE[key]


def get_named(kind: str, name: str, namespace: str | None = None) -> dict | None:
    args = [kind, name]
    if namespace:
        args.extend(["-n", namespace])
    return oc_json(args)


def get_items(kind: str, namespace: str | None = None, all_namespaces: bool = False) -> list[dict]:
    args = [kind]
    if namespace:
        args.extend(["-n", namespace])
    if all_namespaces:
        args.append("-A")
    data = oc_json(args)
    if not data:
        return []
    return list(data.get("items") or [])


def providers() -> list[dict]:
    oauth = get_named("oauth", "cluster")
    if not oauth:
        return []
    return list((oauth.get("spec") or {}).get("identityProviders") or [])


def provider(name: str) -> dict | None:
    for item in providers():
        if item.get("name") == name:
            return item
    return None


def whoami() -> str:
    result = run(["oc", "--context", CTX, "whoami"])
    if result.returncode != 0:
        sys.stderr.write(result.stderr or "oc whoami failed\n")
        sys.exit(2)
    return result.stdout.strip()


def user_groups(user: str) -> list[str]:
    """Groups stored on OpenShift Group objects for this username.

    `oc auth can-i --as` does not load those groups. A real login token does,
    so impersonation has to pass each one with `--as-group`.
    """
    if user.startswith("system:"):
        return []
    found = []
    for item in get_items("group"):
        if user in (item.get("users") or []):
            found.append(item["metadata"]["name"])
    return sorted(found)


def can_i(verb: str, resource: str, namespace: str | None = None, as_user: str | None = None, all_namespaces: bool = False) -> bool:
    cmd = ["oc", "--context", CTX, "auth", "can-i", verb, resource]
    if namespace:
        cmd.extend(["-n", namespace])
    if all_namespaces:
        cmd.append("--all-namespaces")
    if as_user:
        cmd.append(f"--as={as_user}")
        for group in user_groups(as_user):
            cmd.append(f"--as-group={group}")
    result = run(cmd)
    return result.stdout.strip().lower().startswith("yes")


def htpasswd_text() -> str | None:
    secret = get_named("secret", ENV["HTPASSWD_SECRET"], ENV["HTPASSWD_NAMESPACE"])
    if not secret:
        return None
    encoded = (secret.get("data") or {}).get("htpasswd")
    if not encoded:
        return None
    return base64.b64decode(encoded).decode()


def htpasswd_users(text: str) -> dict[str, str]:
    users: dict[str, str] = {}
    for line in text.splitlines():
        if ":" not in line or line.startswith("#"):
            continue
        user, hashed = line.split(":", 1)
        users[user] = hashed
    return users


def password_matches(text: str, user: str, password: str) -> bool | None:
    if not shutil_which("htpasswd"):
        return None
    with tempfile.NamedTemporaryFile("w", delete=False) as handle:
        handle.write(text)
        if not text.endswith("\n"):
            handle.write("\n")
        path = handle.name
    try:
        result = run(["htpasswd", "-vb", path, user, password], timeout=20)
        return result.returncode == 0
    finally:
        os.unlink(path)


def shutil_which(name: str) -> bool:
    from shutil import which

    return which(name) is not None


def deployment_ready(namespace: str, name: str) -> tuple[bool, dict | None]:
    dep = get_named("deployment", name, namespace)
    if not dep:
        return False, None
    replicas = int((dep.get("spec") or {}).get("replicas") or 1)
    status = dep.get("status") or {}
    ready = int(status.get("readyReplicas") or 0)
    available = int(status.get("availableReplicas") or 0)
    return replicas >= 1 and ready >= replicas and available >= replicas, dep


def container(dep: dict, name: str | None = None) -> dict:
    containers = dep["spec"]["template"]["spec"]["containers"]
    if name:
        for item in containers:
            if item.get("name") == name:
                return item
    return containers[0]


def env_by_name(ctr: dict) -> dict[str, dict]:
    return {item.get("name"): item for item in (ctr.get("env") or [])}


def route_admitted(route: dict) -> bool:
    for ingress in (route.get("status") or {}).get("ingress") or []:
        for condition in ingress.get("conditions") or []:
            if condition.get("type") == "Admitted" and condition.get("status") == "True":
                return True
    return False


def hard_matches(actual: dict | None, expected: dict[str, tuple[str, str]]) -> tuple[bool, str]:
    if not isinstance(actual, dict):
        actual = {}
    mismatches = []
    for key, (value, kind) in expected.items():
        if not qty_equal(actual.get(key), value, kind):
            mismatches.append(f"{key}={actual.get(key)!r} expected {value}")
    return not mismatches, "; ".join(mismatches)


def template_objects(template: dict) -> list[dict]:
    return list(template.get("objects") or [])


def check_safety() -> None:
    G.section("safety")
    who = whoami()
    G.check(who in ("admin", "kubeadmin"), "current context user is admin or kubeadmin", f"whoami={who}")

    web_pv = ENV.get("WEB_PV", "").strip()
    if web_pv:
        G.check(get_named("pv", web_pv) is not None, f"pre-existing pv {web_pv} is still present")


def check_preserved_admin_provider() -> None:
    """Task 01 only. Empty PRESERVE_IDP means this cluster has no extra login to keep."""
    name = ENV.get("PRESERVE_IDP", "").strip()
    if not name:
        return
    item = provider(name)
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
    admin = get_named("user", "admin")
    identities = (admin or {}).get("identities") or []
    G.check(any(str(entry).startswith(f"{name}:") for entry in identities), f"admin still has a {name} identity")


def check_01() -> None:
    G.section("01 htpasswd")
    check_preserved_admin_provider()
    item = provider(ENV["HTPASSWD_IDP"])
    G.check(item is not None, "identity provider ex280-htpasswd exists")
    if not item:
        G.check(False, "provider type is HTPasswd", "provider missing")
        G.check(False, "provider mapping method is claim", "provider missing")
        G.check(False, "provider fileData secret is ex280-htpasswd", "provider missing")
    else:
        G.check(item.get("type") == "HTPasswd", "provider type is HTPasswd", f"type={item.get('type')}")
        G.check(item.get("mappingMethod") == "claim", "provider mapping method is claim", f"mapping={item.get('mappingMethod')}")
        file_data = ((item.get("htpasswd") or {}).get("fileData") or {}).get("name")
        G.check(file_data == ENV["HTPASSWD_SECRET"], "provider fileData secret is ex280-htpasswd", f"name={file_data}")

    text = htpasswd_text()
    G.check(text is not None, "secret ex280-htpasswd in openshift-config has key htpasswd")
    if text is None:
        for user in (ENV["USER_DEVA"], ENV["USER_DEVB"], ENV["USER_LEAD"]):
            G.check(False, f"htpasswd file contains {user}", "secret missing")
        return
    users = htpasswd_users(text)
    for user in (ENV["USER_DEVA"], ENV["USER_DEVB"], ENV["USER_LEAD"]):
        hashed = users.get(user, "")
        G.check(user in users and hashed.startswith(("$2y$", "$2a$", "$2b$")), f"htpasswd file contains bcrypt user {user}")


def check_02() -> None:
    G.section("02 users rbac")
    text = htpasswd_text()
    if text is None:
        G.check(False, "htpasswd secret is readable for password checks", "secret missing")
    elif not shutil_which("htpasswd"):
        G.check(False, "htpasswd command is installed for password checks")
    else:
        users = htpasswd_users(text)
        new_ok = password_matches(text, ENV["USER_DEVA"], ENV["PASS_DEVA_NEW"])
        old_ok = password_matches(text, ENV["USER_DEVA"], ENV["PASS_DEVA_OLD"])
        devb_ok = password_matches(text, ENV["USER_DEVB"], ENV["PASS_DEVB"])
        lead_ok = password_matches(text, ENV["USER_LEAD"], ENV["PASS_LEAD"])
        G.check(new_ok is True, f"{ENV['USER_DEVA']} password is the new lab password")
        G.check(old_ok is False, f"{ENV['USER_DEVA']} old password no longer matches")
        G.check(devb_ok is True, f"{ENV['USER_DEVB']} password is unchanged")
        G.check(lead_ok is True, f"{ENV['USER_LEAD']} password is unchanged")
        G.check(ENV["USER_TEMP"] not in users, f"{ENV['USER_TEMP']} is gone from the htpasswd file")

    for user in (ENV["USER_DEVA"], ENV["USER_DEVB"], ENV["USER_LEAD"]):
        record = get_named("user", user)
        G.check(record is not None, f"user {user} exists")
        identity = get_named("identity", f"{ENV['HTPASSWD_IDP']}:{user}")
        G.check(identity is not None, f"identity {ENV['HTPASSWD_IDP']}:{user} exists")
        G.check(record is not None and not can_i("*", "*", as_user=user, all_namespaces=True), f"{user} is not cluster-admin")

    deva_exists = get_named("user", ENV["USER_DEVA"]) is not None
    G.check(deva_exists and get_named("user", ENV["USER_TEMP"]) is None, f"user {ENV['USER_TEMP']} has been deleted")
    G.check(
        deva_exists and get_named("identity", f"{ENV['HTPASSWD_IDP']}:{ENV['USER_TEMP']}") is None,
        f"identity for {ENV['USER_TEMP']} has been deleted",
    )

    shop = ENV["PROJECT_SHOP"]
    G.check(get_named("project", shop) is not None or get_named("namespace", shop) is not None, f"project {shop} exists")

    developers = get_named("group", ENV["GROUP_DEVELOPERS"])
    leads = get_named("group", ENV["GROUP_LEADS"])
    dev_users = set((developers or {}).get("users") or [])
    lead_users = set((leads or {}).get("users") or [])
    G.check(dev_users >= {ENV["USER_DEVA"], ENV["USER_DEVB"]}, f"group {ENV['GROUP_DEVELOPERS']} contains both developers", f"users={sorted(dev_users)}")
    G.check(ENV["USER_LEAD"] in lead_users, f"group {ENV['GROUP_LEADS']} contains {ENV['USER_LEAD']}", f"users={sorted(lead_users)}")

    bindings = get_items("rolebinding", shop)
    G.check(
        binding_has(bindings, "edit", "Group", ENV["GROUP_DEVELOPERS"]),
        f"group {ENV['GROUP_DEVELOPERS']} has edit on {shop}",
    )
    G.check(
        binding_has(bindings, "admin", "Group", ENV["GROUP_LEADS"]),
        f"group {ENV['GROUP_LEADS']} has admin on {shop}",
    )
    G.check(
        get_named("user", ENV["USER_DEVB"]) is not None and can_i("get", "pods", shop, as_user=ENV["USER_DEVB"]),
        f"{ENV['USER_DEVB']} can get pods in {shop}",
    )
    G.check(
        get_named("user", ENV["USER_DEVA"]) is not None and not can_i("create", "rolebindings", shop, as_user=ENV["USER_DEVA"]),
        f"{ENV['USER_DEVA']} cannot create rolebindings in {shop}",
    )
    G.check(
        get_named("user", ENV["USER_LEAD"]) is not None and can_i("create", "rolebindings", shop, as_user=ENV["USER_LEAD"]),
        f"{ENV['USER_LEAD']} can create rolebindings in {shop}",
    )


def binding_has(bindings: list[dict], role: str, kind: str, name: str) -> bool:
    for binding in bindings:
        role_ref = binding.get("roleRef") or {}
        if role_ref.get("name") != role:
            continue
        for subject in binding.get("subjects") or []:
            if subject.get("kind") == kind and subject.get("name") == name:
                return True
    return False


SHOP_QUOTA = {
    "pods": ("10", "count"),
    "requests.cpu": ("2", "cpu"),
    "requests.memory": ("2Gi", "mem"),
    "limits.cpu": ("4", "cpu"),
    "limits.memory": ("4Gi", "mem"),
}
TEMPLATE_QUOTA = {
    "pods": ("20", "count"),
    "requests.cpu": ("2", "cpu"),
    "requests.memory": ("4Gi", "mem"),
    "limits.cpu": ("4", "cpu"),
    "limits.memory": ("8Gi", "mem"),
}
CLUSTER_QUOTA = {
    "pods": ("20", "count"),
    "requests.cpu": ("4", "cpu"),
    "requests.memory": ("8Gi", "mem"),
    "limits.cpu": ("8", "cpu"),
    "limits.memory": ("8Gi", "mem"),
}
LIMITS = {
    "max": {"cpu": ("1", "cpu"), "memory": ("1Gi", "mem")},
    "min": {"cpu": ("10m", "cpu"), "memory": ("16Mi", "mem")},
    "default": {"cpu": ("200m", "cpu"), "memory": ("256Mi", "mem")},
    "defaultRequest": {"cpu": ("50m", "cpu"), "memory": ("64Mi", "mem")},
}


def check_03() -> None:
    G.section("03 self-service")
    shop = ENV["PROJECT_SHOP"]
    quota = get_named("resourcequota", "ex280-shop-quota", shop)
    ok, detail = hard_matches(((quota or {}).get("spec") or {}).get("hard"), SHOP_QUOTA)
    G.check(quota is not None and ok, "resourcequota ex280-shop-quota has the shop limits", detail)

    limit = get_named("limitrange", "ex280-shop-limits", shop)
    container_limit = None
    for item in ((limit or {}).get("spec") or {}).get("limits") or []:
        if item.get("type") == "Container":
            container_limit = item
    limit_ok = True
    limit_detail = []
    if container_limit is None:
        limit_ok = False
        limit_detail.append("no Container limit")
    else:
        for field, expected in LIMITS.items():
            actual = container_limit.get(field) or {}
            matched, detail = hard_matches(actual, expected)
            if not matched:
                limit_ok = False
                limit_detail.append(f"{field}: {detail}")
    G.check(limit_ok, "limitrange ex280-shop-limits sets container defaults and bounds", "; ".join(limit_detail))

    template = get_named("template", "ex280-project-request", "openshift-config")
    G.check(template is not None, "template ex280-project-request exists in openshift-config")
    if template:
        names = {item.get("name") for item in template.get("parameters") or []}
        required = {"PROJECT_NAME", "PROJECT_DISPLAYNAME", "PROJECT_DESCRIPTION", "PROJECT_ADMIN_USER", "PROJECT_REQUESTING_USER"}
        G.check(required <= names, "project template declares the five project parameters", f"missing={sorted(required - names)}")
        objects = template_objects(template)
        project = next((item for item in objects if isinstance(item, dict) and item.get("kind") == "Project"), None)
        labels = ((project or {}).get("metadata") or {}).get("labels")
        if isinstance(labels, dict):
            label_ok = labels.get("ex280.lab/managed") in ("true", True)
            label_detail = "" if label_ok else f"labels={labels}"
        else:
            label_ok = False
            label_detail = (
                'metadata.labels must be a map, for example:\n'
                '          labels:\n'
                '            ex280.lab/managed: "true"'
            )
            if labels is not None:
                label_detail = f"labels is a {type(labels).__name__} ({labels!r}). {label_detail}"
        G.check(label_ok, "project template labels new projects ex280.lab/managed=true", label_detail)
        binding = next((item for item in objects if item.get("kind") == "RoleBinding"), None)
        role_name = ((binding or {}).get("roleRef") or {}).get("name")
        subject_names = [subject.get("name") for subject in (binding or {}).get("subjects") or []]
        G.check(role_name == "admin" and "${PROJECT_ADMIN_USER}" in subject_names, "project template grants admin to ${PROJECT_ADMIN_USER}")
        default_quota = next((item for item in objects if item.get("kind") == "ResourceQuota" and (item.get("metadata") or {}).get("name") == "ex280-default-quota"), None)
        quota_ok, quota_detail = hard_matches(((default_quota or {}).get("spec") or {}).get("hard"), TEMPLATE_QUOTA)
        G.check(default_quota is not None and quota_ok, "project template includes resourcequota ex280-default-quota", quota_detail)
        default_limit = next((item for item in objects if isinstance(item, dict) and item.get("kind") == "LimitRange" and (item.get("metadata") or {}).get("name") == "ex280-default-limits"), None)
        template_container = None
        for item in ((default_limit or {}).get("spec") or {}).get("limits") or []:
            if isinstance(item, dict) and item.get("type") == "Container":
                template_container = item
        template_limit_ok = template_container is not None
        template_limit_detail = [] if template_limit_ok else ["no Container limit"]
        if template_container is not None:
            for field, expected in LIMITS.items():
                matched, detail = hard_matches(template_container.get(field) or {}, expected)
                if not matched:
                    template_limit_ok = False
                    template_limit_detail.append(f"{field}: {detail}")
        G.check(template_limit_ok, "project template includes limitrange ex280-default-limits", "; ".join(template_limit_detail))
    else:
        for message in (
            "project template declares the five project parameters",
            "project template labels new projects ex280.lab/managed=true",
            "project template grants admin to ${PROJECT_ADMIN_USER}",
            "project template includes resourcequota ex280-default-quota",
            "project template includes limitrange ex280-default-limits",
        ):
            G.check(False, message, "template missing")

    project_config = get_named("project.config.openshift.io", "cluster")
    template_name = (((project_config or {}).get("spec") or {}).get("projectRequestTemplate") or {}).get("name")
    G.check(template_name == "ex280-project-request", "cluster project request template is ex280-project-request", f"name={template_name}")

    cluster_quota = get_named("clusterresourcequota", "ex280-developers-quota")
    selector = ((((cluster_quota or {}).get("spec") or {}).get("selector") or {}).get("labels") or {}).get("matchLabels") or {}
    quota_ok, quota_detail = hard_matches((((cluster_quota or {}).get("spec") or {}).get("quota") or {}).get("hard"), CLUSTER_QUOTA)
    G.check(
        selector.get("ex280.lab/quota-group") == ENV["GROUP_DEVELOPERS"] and quota_ok,
        "clusterresourcequota ex280-developers-quota selects the developers label",
        quota_detail or f"selector={selector}",
    )
    shop_ns = get_named("namespace", shop)
    shop_labels = ((shop_ns or {}).get("metadata") or {}).get("labels") or {}
    G.check(shop_labels.get("ex280.lab/quota-group") == ENV["GROUP_DEVELOPERS"], f"{shop} is labeled for the developers cluster quota")


def resources_match(ctr: dict) -> bool:
    resources = ctr.get("resources") or {}
    requests = resources.get("requests") or {}
    limits = resources.get("limits") or {}
    return (
        qty_equal(requests.get("cpu"), "50m", "cpu")
        and qty_equal(requests.get("memory"), "64Mi", "mem")
        and qty_equal(limits.get("cpu"), "200m", "cpu")
        and qty_equal(limits.get("memory"), "256Mi", "mem")
    )


def check_04() -> None:
    G.section("04 manifests")
    shop = ENV["PROJECT_SHOP"]
    ready, dep = deployment_ready(shop, "ex280-hello")
    G.check(ready, "deployment ex280-hello is available")
    if not dep:
        for message in (
            "deployment image is origin-hello-openshift",
            "deployment selects app=ex280-hello",
            "container listens on 8080 and has the lab resource sizes",
        ):
            G.check(False, message, "deployment missing")
    else:
        ctr = container(dep, "hello") if any(item.get("name") == "hello" for item in dep["spec"]["template"]["spec"]["containers"]) else container(dep)
        image = ctr.get("image") or ""
        G.check("origin-hello-openshift" in image and "ex280-missing-tag" not in image, "deployment image is origin-hello-openshift", image)
        selector = ((dep.get("spec") or {}).get("selector") or {}).get("matchLabels") or {}
        labels = ((dep["spec"]["template"].get("metadata") or {}).get("labels") or {})
        G.check(selector.get("app") == "ex280-hello" and labels.get("app") == "ex280-hello", "deployment selects app=ex280-hello")
        ports = [port_number(item.get("containerPort")) for item in ctr.get("ports") or []]
        G.check(8080 in ports and resources_match(ctr), "container listens on 8080 and has the lab resource sizes", f"ports={ports}")

    service = get_named("service", "ex280-hello", shop)
    spec = (service or {}).get("spec") or {}
    service_type = spec.get("type") or "ClusterIP"
    selector = spec.get("selector") or {}
    ports = spec.get("ports") or []
    G.check(
        service is not None and service_type == "ClusterIP" and selector.get("app") == "ex280-hello" and any(port_number(item.get("port")) == 8080 for item in ports),
        "service ex280-hello is ClusterIP port 8080 for app=ex280-hello",
        f"type={service_type} selector={selector}",
    )

    host = f"ex280-hello.{ENV['APPS_DOMAIN']}"
    route = get_named("route", "ex280-hello", shop)
    tls = ((route or {}).get("spec") or {}).get("tls") or {}
    to_name = ((((route or {}).get("spec") or {}).get("to") or {}).get("name"))
    G.check(
        route is not None
        and ((route.get("spec") or {}).get("host") == host)
        and tls.get("termination") == "edge"
        and to_name == "ex280-hello"
        and route_admitted(route or {}),
        f"route ex280-hello is an admitted edge route at {host}",
    )


def mounted_source(dep: dict, ctr: dict, path: str) -> dict | None:
    mounts = {item.get("mountPath"): item for item in ctr.get("volumeMounts") or []}
    mount = mounts.get(path)
    if not mount:
        return None
    for volume in dep["spec"]["template"]["spec"].get("volumes") or []:
        if volume.get("name") == mount.get("name"):
            return volume
    return None


def check_05() -> None:
    G.section("05 secrets configmaps")
    shop = ENV["PROJECT_SHOP"]
    config = get_named("configmap", "ex280-hello-config", shop)
    greeting = ((config or {}).get("data") or {}).get("GREETING")
    G.check(greeting == "welcome", "configmap ex280-hello-config GREETING=welcome", f"GREETING={greeting!r}")

    secret = get_named("secret", "ex280-hello-secret", shop)
    token = ((secret or {}).get("data") or {}).get("APP_TOKEN")
    decoded = base64.b64decode(token).decode() if token else ""
    G.check(decoded == "lab-token-280", "secret ex280-hello-secret APP_TOKEN is the lab token")

    ready, dep = deployment_ready(shop, "ex280-hello")
    G.check(ready, "deployment ex280-hello is available with config injected")
    if not dep:
        G.check(False, "GREETING and APP_TOKEN are env vars from the configmap and secret", "deployment missing")
        G.check(False, "config and secret are mounted at /etc/ex280/config and /etc/ex280/secret", "deployment missing")
        return
    ctr = container(dep)
    env = env_by_name(ctr)
    greeting_ref = ((env.get("GREETING") or {}).get("valueFrom") or {}).get("configMapKeyRef") or {}
    token_ref = ((env.get("APP_TOKEN") or {}).get("valueFrom") or {}).get("secretKeyRef") or {}
    G.check(
        greeting_ref.get("name") == "ex280-hello-config"
        and greeting_ref.get("key") == "GREETING"
        and token_ref.get("name") == "ex280-hello-secret"
        and token_ref.get("key") == "APP_TOKEN",
        "GREETING and APP_TOKEN are env vars from the configmap and secret",
    )
    config_vol = mounted_source(dep, ctr, "/etc/ex280/config") or {}
    secret_vol = mounted_source(dep, ctr, "/etc/ex280/secret") or {}
    G.check(
        ((config_vol.get("configMap") or {}).get("name") == "ex280-hello-config")
        and ((secret_vol.get("secret") or {}).get("secretName") == "ex280-hello-secret"),
        "config and secret are mounted at /etc/ex280/config and /etc/ex280/secret",
    )


def check_06() -> None:
    G.section("06 kustomize")
    shop = ENV["PROJECT_SHOP"]
    dep = get_named("deployment", "ex280-hello", shop)
    replicas = int(((dep or {}).get("spec") or {}).get("replicas") or 0)
    G.check(replicas == 2, "deployment ex280-hello runs 2 replicas", f"replicas={replicas}")
    if not dep:
        G.check(False, "container env OVERLAY=edge", "deployment missing")
        return
    env = env_by_name(container(dep))
    G.check((env.get("OVERLAY") or {}).get("value") == "edge", "container env OVERLAY=edge", f"value={(env.get('OVERLAY') or {}).get('value')!r}")


def check_07() -> None:
    G.section("07 templates helm")
    shop = ENV["PROJECT_SHOP"]
    template = get_named("template", "ex280-template", shop)
    names = {item.get("name") for item in (template or {}).get("parameters") or []}
    objects = template_objects(template or {})
    has_deployment = any(item.get("kind") == "Deployment" for item in objects)
    G.check(template is not None and {"NAME", "REPLICAS"} <= names and has_deployment, "template ex280-template in ex280-shop parameters NAME and REPLICAS")

    ready, dep = deployment_ready(shop, "ex280-from-template")
    image = ""
    if dep:
        image = container(dep).get("image") or ""
    G.check(ready and "origin-hello-openshift" in image, "deployment ex280-from-template is available from the template", image)

    helm_ns = "ex280-helm"
    G.check(get_named("namespace", helm_ns) is not None, "namespace ex280-helm exists")
    web_ready, web = deployment_ready(helm_ns, "ex280-web")
    web_image = container(web).get("image") if web else ""
    G.check(web_ready and "origin-hello-openshift" in (web_image or ""), "deployment ex280-web is available", web_image or "")
    service = get_named("service", "ex280-web", helm_ns)
    G.check(service is not None, "service ex280-web exists")
    secrets = get_items("secret", helm_ns)
    helm_ok = False
    for secret in secrets:
        labels = secret["metadata"].get("labels") or {}
        if labels.get("owner") == "helm" and labels.get("name") == "ex280-web" and labels.get("status") == "deployed":
            helm_ok = True
    G.check(helm_ok, "helm release ex280-web is deployed in ex280-helm")


def cert_matches(pem: str, host: str) -> bool:
    if not shutil_which("openssl") or not pem.strip():
        return False
    with tempfile.NamedTemporaryFile("w", delete=False) as handle:
        handle.write(pem)
        path = handle.name
    try:
        result = run(["openssl", "x509", "-in", path, "-noout", "-subject", "-ext", "subjectAltName"], timeout=20)
        blob = (result.stdout or "") + (result.stderr or "")
        if result.returncode != 0:
            result = run(["openssl", "x509", "-in", path, "-noout", "-subject"], timeout=20)
            blob = (result.stdout or "") + (result.stderr or "")
        return host in blob
    finally:
        os.unlink(path)


def check_08() -> None:
    G.section("08 tls route")
    ingress = get_named("ingresscontroller", "default", "openshift-ingress-operator")
    domain = ((ingress or {}).get("status") or {}).get("domain")
    publishing = ((((ingress or {}).get("status") or {}).get("endpointPublishingStrategy") or {}).get("type"))
    G.check(domain == ENV["APPS_DOMAIN"], "default ingress controller domain matches cluster.env", f"domain={domain} publishing={publishing}")

    host = f"ex280-hello-tls.{ENV['APPS_DOMAIN']}"
    route = get_named("route", "ex280-hello-tls", ENV["PROJECT_SHOP"])
    spec = (route or {}).get("spec") or {}
    tls = spec.get("tls") or {}
    termination = tls.get("termination")
    G.check(
        route is not None and spec.get("host") == host and termination in ("edge", "reencrypt") and (tls.get("certificate") or "").strip() and (tls.get("key") or "").strip(),
        f"route ex280-hello-tls has a certificate at {host}",
        f"termination={termination}",
    )
    G.check(route is not None and route_admitted(route or {}), "route ex280-hello-tls is admitted")
    if route and (tls.get("certificate") or "").strip():
        G.check(cert_matches(tls.get("certificate") or "", host), "route certificate names the route host")
    else:
        G.check(False, "route certificate names the route host", "certificate missing")


def policy_ok(policy: dict) -> bool:
    spec = policy.get("spec") or {}
    selector = (spec.get("podSelector") or {}).get("matchLabels") or {}
    if selector.get("app") != "ex280-db":
        return False
    if "Ingress" not in (spec.get("policyTypes") or []):
        return False
    for rule in spec.get("ingress") or []:
        port_ok = any(port_number(item.get("port")) == 8080 for item in rule.get("ports") or [])
        combined = False
        for source in rule.get("from") or []:
            ns_labels = ((source.get("namespaceSelector") or {}).get("matchLabels") or {})
            pod_labels = ((source.get("podSelector") or {}).get("matchLabels") or {})
            if ns_labels.get("ex280.lab/network") == "clients" and pod_labels.get("access") == "allow":
                combined = True
        if port_ok and combined:
            return True
    return False


def tcp_open(namespace: str, deploy: str, host: str) -> bool:
    cmd = [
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
    ]
    try:
        result = run(cmd, timeout=25)
    except subprocess.TimeoutExpired:
        return False
    return result.returncode == 0


def service_port_8080(service: dict | None) -> bool:
    ports = ((service or {}).get("spec") or {}).get("ports") or []
    for item in ports:
        if port_number(item.get("port")) != 8080:
            continue
        target = item.get("targetPort")
        if target in (None, "") or port_number(target) == 8080:
            return True
    return False


def check_09() -> None:
    G.section("09 network policy")
    db_ready, db = deployment_ready("ex280-db", "ex280-db")
    allow_ready, allow = deployment_ready("ex280-check", "ex280-client-allow")
    deny_ready, deny = deployment_ready("ex280-check", "ex280-client-deny")
    G.check(db_ready, "deployment ex280-db is available")
    G.check(allow_ready, "deployment ex280-client-allow is available")
    G.check(deny_ready, "deployment ex280-client-deny is available")

    def labels_of(dep: dict | None) -> dict:
        if not dep:
            return {}
        return (dep["spec"]["template"].get("metadata") or {}).get("labels") or {}

    db_labels = labels_of(db)
    allow_labels = labels_of(allow)
    deny_labels = labels_of(deny)
    check_ns = get_named("namespace", "ex280-check")
    check_labels = ((check_ns or {}).get("metadata") or {}).get("labels") or {}
    G.check(db_labels.get("app") == "ex280-db", "ex280-db pods are labeled app=ex280-db")
    G.check(check_labels.get("ex280.lab/network") == "clients", "namespace ex280-check is labeled ex280.lab/network=clients")
    G.check(allow_labels.get("app") == "ex280-client" and allow_labels.get("access") == "allow", "allow client is labeled access=allow")
    G.check(deny_labels.get("app") == "ex280-client" and deny_labels.get("access") == "deny", "deny client is labeled access=deny")

    service = get_named("service", "ex280-db", "ex280-db")
    selector = ((service or {}).get("spec") or {}).get("selector") or {}
    G.check(selector.get("app") == "ex280-db" and service_port_8080(service), "service ex280-db targets the database pods on 8080")

    policy = get_named("networkpolicy", "ex280-db-allow", "ex280-db")
    G.check(policy is not None and policy_ok(policy or {}), "networkpolicy ex280-db-allow allows the labeled client namespace on TCP 8080")

    host = "ex280-db.ex280-db.svc"
    if db_ready and allow_ready and deny_ready:
        G.check(tcp_open("ex280-check", "ex280-client-allow", host), "allow client can open TCP 8080 to ex280-db")
        G.check(not tcp_open("ex280-check", "ex280-client-deny", host), "deny client cannot open TCP 8080 to ex280-db")
    else:
        G.check(False, "allow client can open TCP 8080 to ex280-db", "pods are not ready")
        G.check(False, "deny client cannot open TCP 8080 to ex280-db", "pods are not ready")


def check_10() -> None:
    G.section("10 load balancer")
    namespace = "ex280-tcp"
    ready, dep = deployment_ready(namespace, "ex280-tcp")
    image = container(dep).get("image") if dep else ""
    G.check(ready and "origin-hello-openshift" in (image or ""), "deployment ex280-tcp is available", image or "")
    service = get_named("service", "ex280-tcp", namespace)
    spec = (service or {}).get("spec") or {}
    ports = spec.get("ports") or []
    G.check(spec.get("type") == "LoadBalancer" and any(port_number(item.get("port")) == 8080 for item in ports), "service ex280-tcp is LoadBalancer port 8080")


def sa_has_anyuid(namespace: str, service_account: str) -> bool:
    username = f"system:serviceaccount:{namespace}:{service_account}"
    for binding in get_items("clusterrolebinding"):
        if (binding.get("roleRef") or {}).get("name") != "system:openshift:scc:anyuid":
            continue
        for subject in binding.get("subjects") or []:
            if subject.get("name") in (username, service_account) and (
                subject.get("kind") != "ServiceAccount" or subject.get("namespace") in (None, namespace)
            ):
                if subject.get("kind") == "ServiceAccount" and subject.get("namespace") not in (None, namespace):
                    continue
                if subject.get("name") == username or (
                    subject.get("kind") == "ServiceAccount" and subject.get("name") == service_account and subject.get("namespace") == namespace
                ):
                    return True
    return False


def check_11() -> None:
    G.section("11 app security")
    namespace = "ex280-secure"
    account = get_named("serviceaccount", "ex280-worker", namespace)
    G.check(account is not None, "serviceaccount ex280-worker exists")
    role = get_named("role", "ex280-pod-reader", namespace)
    rules = (role or {}).get("rules") or []
    pod_rule = False
    extra = False
    for rule in rules:
        resources = rule.get("resources") or []
        verbs = set(rule.get("verbs") or [])
        groups = rule.get("apiGroups") or [""]
        if resources == ["pods"] and verbs == {"get", "list"} and groups in ([], [""]):
            pod_rule = True
        else:
            extra = True
    G.check(pod_rule and not extra, "role ex280-pod-reader allows only get and list on pods")
    bindings = get_items("rolebinding", namespace)
    G.check(binding_has(bindings, "ex280-pod-reader", "ServiceAccount", "ex280-worker"), "rolebinding grants ex280-pod-reader to the service account")

    secret = get_named("secret", "ex280-app-secret", namespace)
    token = ((secret or {}).get("data") or {}).get("TOKEN")
    decoded = base64.b64decode(token).decode() if token else ""
    G.check(decoded == "ex280-lab-token", "secret ex280-app-secret TOKEN is the lab token")

    ready, dep = deployment_ready(namespace, "ex280-worker")
    uid = None
    mount_ok = False
    sa_name = None
    if dep:
        pod_spec = dep["spec"]["template"]["spec"]
        sa_name = pod_spec.get("serviceAccountName")
        ctr = container(dep)
        security = ctr.get("securityContext") or {}
        pod_security = pod_spec.get("securityContext") or {}
        uid = security.get("runAsUser", pod_security.get("runAsUser"))
        volume = mounted_source(dep, ctr, "/var/run/ex280") or {}
        mount_ok = ((volume.get("secret") or {}).get("secretName") == "ex280-app-secret")
    G.check(ready and sa_name == "ex280-worker" and uid == 1000 and mount_ok, "pod runs as uid 1000 with the secret mounted at /var/run/ex280", f"uid={uid} sa={sa_name}")

    sa_user = "system:serviceaccount:ex280-secure:ex280-worker"
    G.check(sa_has_anyuid(namespace, "ex280-worker"), "service account is granted SCC anyuid")
    G.check(can_i("use", "securitycontextconstraints/anyuid", as_user=sa_user), "service account can use SCC anyuid")
    G.check(account is not None and can_i("get", "pods", namespace, as_user=sa_user), "service account can get pods")
    G.check(account is not None and not can_i("delete", "pods", namespace, as_user=sa_user), "service account cannot delete pods")
    G.check(account is not None and not can_i("get", "secrets", namespace, as_user=sa_user), "service account cannot get secrets")
    for user in (ENV["USER_DEVA"], ENV["USER_DEVB"], ENV["USER_LEAD"]):
        G.check(
            get_named("user", user) is not None and not can_i("use", "securitycontextconstraints/anyuid", as_user=user),
            f"{user} cannot use SCC anyuid",
        )


def check_12() -> None:
    G.section("12 jobs")
    namespace = "ex280-jobs"
    cron = get_named("cronjob", "ex280-tick", namespace)
    schedule = ((cron or {}).get("spec") or {}).get("schedule")
    G.check(schedule == "*/1 * * * *", "cronjob ex280-tick schedule is */1 * * * *", f"schedule={schedule!r}")
    owned = False
    for item in get_items("job", namespace):
        for owner in (item.get("metadata") or {}).get("ownerReferences") or []:
            if owner.get("kind") == "CronJob" and owner.get("name") == "ex280-tick":
                if int((item.get("status") or {}).get("succeeded") or 0) >= 1:
                    owned = True
    last = ((cron or {}).get("status") or {}).get("lastSuccessfulTime")
    G.check(owned or bool(last), "cronjob ex280-tick has a successful run", "wait for the next minute and grade task 12 again" if cron else "cronjob missing")


def file_integrity_present() -> bool:
    namespace = "openshift-file-integrity"
    if get_named("namespace", namespace) is not None:
        return True
    return get_named("subscription", "file-integrity-operator", namespace) is not None


def check_13() -> None:
    G.section("13 operators")
    namespace = "openshift-file-integrity"
    ns = get_named("namespace", namespace)
    labels = ((ns or {}).get("metadata") or {}).get("labels") or {}
    G.check(labels.get("openshift.io/cluster-monitoring") in ("true", True), "openshift-file-integrity is labeled for cluster monitoring")
    G.check(labels.get("pod-security.kubernetes.io/enforce") == "privileged", "openshift-file-integrity allows privileged pods")
    group = get_named("operatorgroup", "file-integrity-operator", namespace)
    targets = ((group or {}).get("spec") or {}).get("targetNamespaces") or []
    G.check(namespace in targets, "operatorgroup targets openshift-file-integrity")
    sub = get_named("subscription", "file-integrity-operator", namespace)
    spec = (sub or {}).get("spec") or {}
    G.check(
        spec.get("channel") == "stable" and spec.get("name") == "file-integrity-operator" and spec.get("source") == "redhat-operators" and spec.get("sourceNamespace") == "openshift-marketplace",
        "subscription file-integrity-operator uses redhat-operators channel stable",
        f"channel={spec.get('channel')} source={spec.get('source')}",
    )
    phase = None
    for item in get_items("csv", namespace):
        if item["metadata"]["name"].startswith("file-integrity-operator"):
            phase = (item.get("status") or {}).get("phase")
            if phase == "Succeeded":
                break
    G.check(phase == "Succeeded", "file-integrity-operator CSV is Succeeded", f"phase={phase}")


def check_14() -> None:
    G.section("14 observe")
    namespace = "ex280-fix"
    ready, dep = deployment_ready(namespace, "ex280-app")
    image = container(dep).get("image") if dep else ""
    G.check(
        ready and "origin-hello-openshift" in (image or "") and "ex280-missing-tag" not in (image or ""),
        "deployment ex280-app is available with a real hello-openshift tag",
        image or "deployment missing",
    )
    config = get_named("configmap", "ex280-app-config", namespace)
    message = ((config or {}).get("data") or {}).get("MESSAGE")
    G.check(message == "repaired", "configmap ex280-app-config MESSAGE=repaired", f"MESSAGE={message!r}")
    if dep:
        env = env_by_name(container(dep))
        ref = ((env.get("MESSAGE") or {}).get("valueFrom") or {}).get("configMapKeyRef") or {}
        G.check(ref.get("name") == "ex280-app-config" and ref.get("key") == "MESSAGE", "deployment reads MESSAGE from ex280-app-config")
    else:
        G.check(False, "deployment reads MESSAGE from ex280-app-config", "deployment missing")

    space_ready, space = deployment_ready(namespace, "ex280-app-space")
    space_image = container(space).get("image") if space else ""
    G.check(
        space_ready and space_image == "quay.io/openshift/origin-hello-openshift:latest",
        "deployment ex280-app-space image has no extra whitespace",
        repr(space_image),
    )

    scc_ready, scc = deployment_ready(namespace, "ex280-app-scc")
    scc_uid = None
    scc_sa = None
    if scc:
        pod_spec = scc["spec"]["template"]["spec"]
        scc_sa = pod_spec.get("serviceAccountName")
        security = container(scc).get("securityContext") or {}
        scc_uid = security.get("runAsUser", (pod_spec.get("securityContext") or {}).get("runAsUser"))
    G.check(
        scc_ready and scc_sa == "ex280-fix-runner" and scc_uid == 1000 and sa_has_anyuid(namespace, "ex280-fix-runner"),
        "deployment ex280-app-scc runs as uid 1000 on ex280-fix-runner",
        f"uid={scc_uid} sa={scc_sa}",
    )


def prefixed(kind: str, prefix: str) -> list[str]:
    return [item["metadata"]["name"] for item in get_items(kind) if item["metadata"]["name"].startswith(prefix)]


def check_15() -> None:
    G.section("15 cleanup")
    G.check(provider(ENV["HTPASSWD_IDP"]) is None, "identity provider ex280-htpasswd is gone")
    G.check(get_named("secret", ENV["HTPASSWD_SECRET"], ENV["HTPASSWD_NAMESPACE"]) is None, "secret ex280-htpasswd is gone from openshift-config")

    lab_namespaces = prefixed("namespace", "ex280-")
    lab_users = prefixed("user", "ex280-")
    lab_groups = prefixed("group", "ex280-")
    lab_identities = [
        item["metadata"]["name"]
        for item in get_items("identity")
        if item["metadata"]["name"].startswith("ex280-")
    ]
    G.check(not lab_namespaces, "no ex280- namespaces remain", ", ".join(lab_namespaces))
    G.check(not lab_users, "no ex280- users remain", ", ".join(lab_users))
    G.check(not lab_groups, "no ex280- groups remain", ", ".join(lab_groups))
    G.check(not lab_identities, "no ex280- identities remain", ", ".join(lab_identities))
    G.check(not prefixed("clusterresourcequota", "ex280-"), "no ex280- cluster resource quotas remain")
    G.check(get_named("template", "ex280-project-request", "openshift-config") is None, "project template ex280-project-request is gone")

    project_config = get_named("project.config.openshift.io", "cluster")
    template_name = (((project_config or {}).get("spec") or {}).get("projectRequestTemplate") or {}).get("name") or ""
    G.check(template_name != "ex280-project-request", "cluster project request template is no longer ex280-project-request", f"name={template_name or 'unset'}")

    scc_hits = []
    for binding in get_items("clusterrolebinding"):
        for subject in binding.get("subjects") or []:
            name = subject.get("name") or ""
            namespace = subject.get("namespace") or ""
            if name.startswith("ex280-") or name.startswith("system:serviceaccount:ex280-") or namespace.startswith("ex280-"):
                scc_hits.append(f"{binding['metadata']['name']}:{name}")
    G.check(not scc_hits, "no cluster role bindings still grant ex280 users or service accounts", ", ".join(scc_hits))
    G.check(not file_integrity_present(), "file-integrity-operator install is gone")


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
    "13": check_13,
    "14": check_14,
    "15": check_15,
}


def normalize(task: str) -> str:
    if task in ("safety", "all"):
        return task
    if task.isdigit():
        return f"{int(task):02d}"
    return task


def selftest() -> None:
    assert qty_equal("2000m", "2", "cpu")
    assert qty_equal("2Gi", "2048Mi", "mem")
    assert qty_equal("10", "10", "count")
    assert parse_cpu("50m") == 50
    print("selftest ok")


def main(argv: list[str]) -> int:
    if os.environ.get("EX280_SELFTEST") == "1":
        selftest()
        return 0
    if argv and argv[0] in ("-h", "--help"):
        print("usage: ./verify/check.sh [safety|01|...|15|all]")
        return 0
    requested = [normalize(item) for item in argv] or ["all"]
    unknown = [item for item in requested if item not in CHECKS and item not in ("safety", "all")]
    if unknown:
        print("unknown task: " + ", ".join(unknown), file=sys.stderr)
        return 2
    who = whoami()
    print(f"context user: {who}")
    check_safety()
    tasks = list(CHECKS) if "all" in requested else [item for item in requested if item != "safety"]
    if "all" in requested:
        tasks = [item for item in tasks if item != "15"]
    for task in tasks:
        CHECKS[task]()
    print(f"\n{G.passed} passed, {G.failed} failed")
    return 1 if G.failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
