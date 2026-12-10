"""Static security checks complement the real Docker/Nginx runtime QA.

These tests inspect the delivered topology and important failure-handling rules.
The integration runner separately proves actual routing and network reachability.
"""
import ast
import ipaddress
from pathlib import Path
import re

import yaml


ROOT = Path(__file__).resolve().parents[1]
COMPOSE = yaml.safe_load((ROOT / "docker-compose.yml").read_text(encoding="utf-8"))
SERVICES = COMPOSE["services"]
NETWORKS = COMPOSE["networks"]
NGINX = re.sub(r"#.*", "", (ROOT / "nginx.conf").read_text(encoding="utf-8"))
APP = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))


def attached_networks(service):
    return set(service.get("networks", []))


def upstream_body():
    match = re.search(r"\bupstream\s+app_servers\s*\{([^{}]+)\}", NGINX, re.S)
    assert match, "The documented app_servers upstream pool is missing."
    return match.group(1)


def directive(name, text=NGINX):
    match = re.search(rf"\b{re.escape(name)}\s+([^;]+);", text)
    assert match, f"Missing Nginx directive: {name}"
    return match.group(1).strip()


def test_backend_ports_are_not_published_or_using_host_network():
    for name in ("backend1", "backend2"):
        service = SERVICES[name]
        assert not service.get("ports"), f"{name} must not publish a host port."
        assert service.get("network_mode") != "host"
        assert not service.get("privileged", False)


def test_backends_have_only_a_private_network_interface():
    for name in ("backend1", "backend2"):
        assert attached_networks(SERVICES[name]) == {"private_subnet"}


def test_nginx_is_the_only_service_connected_to_both_tiers():
    dual_homed = [
        name for name, service in SERVICES.items()
        if {"public_subnet", "private_subnet"}.issubset(attached_networks(service))
    ]
    assert dual_homed == ["nginx"]
    assert attached_networks(SERVICES["nginx"]) == {"public_subnet", "private_subnet"}


def test_private_bridge_is_internal_and_has_an_isolated_gateway():
    private = NETWORKS["private_subnet"]
    assert private.get("driver") == "bridge"
    assert private.get("internal") is True
    assert private.get("driver_opts", {}).get(
        "com.docker.network.bridge.gateway_mode_ipv4"
    ) == "isolated"


def test_subnet_ranges_are_explicit_private_and_nonoverlapping():
    public = NETWORKS["public_subnet"]
    private = NETWORKS["private_subnet"]
    assert public.get("driver") == "bridge"
    assert public.get("internal", False) is False
    public_cidr = ipaddress.ip_network(public["ipam"]["config"][0]["subnet"])
    private_cidr = ipaddress.ip_network(private["ipam"]["config"][0]["subnet"])
    assert public_cidr.is_private and private_cidr.is_private
    assert not public_cidr.overlaps(private_cidr)


def test_only_gateway_publishes_the_documented_loopback_port():
    publishers = [name for name, service in SERVICES.items() if service.get("ports")]
    assert publishers == ["nginx"]
    bindings = SERVICES["nginx"]["ports"]
    assert len(bindings) == 1
    binding = bindings[0]
    if isinstance(binding, str):
        effective_default = re.sub(r"\$\{[^}:]+:-([^}]+)\}", r"\1", binding)
        assert effective_default == "127.0.0.1:8080:80"
    else:
        assert binding["host_ip"] == "127.0.0.1"
        assert str(binding["published"]) == "8080"
        assert int(binding["target"]) == 80


def test_container_base_images_use_version_tags_instead_of_floating_aliases():
    nginx_image = SERVICES["nginx"]["image"]
    assert re.fullmatch(r"nginx:\d+\.\d+\.\d+-alpine(?:@sha256:[0-9a-f]{64})?", nginx_image)
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    base = re.search(r"^FROM\s+(\S+)", dockerfile, re.M)
    assert base
    assert re.fullmatch(r"python:\d+\.\d+\.\d+-slim-bookworm(?:@sha256:[0-9a-f]{64})?", base.group(1))


def test_upstreams_use_service_names_and_runtime_docker_dns_resolution():
    body = upstream_body()
    servers = re.findall(r"\bserver\s+([^;]+);", body)
    assert len(servers) == 2
    assert {server.split()[0] for server in servers} == {"backend1:3000", "backend2:3000"}
    for server in servers:
        assert "resolve" in server.split()
        assert "max_fails=1" in server.split()
        assert "fail_timeout=2s" in server.split()
    assert directive("zone", body).split()[0] == "app_servers"
    assert "127.0.0.11" in directive("resolver").split()
    assert "valid=2s" in directive("resolver").split()
    assert directive("resolver_timeout") != "0"


def test_equal_round_robin_has_one_worker_and_no_sticky_algorithm():
    assert directive("worker_processes") == "1"
    body = upstream_body()
    assert not re.search(r"\b(?:ip_hash|hash|least_conn|random)\b", body)
    weights = re.findall(r"\bweight=(\d+)\b", body)
    assert not weights or weights == ["1", "1"]


def test_failover_has_bounded_safe_retries_and_connection_timeouts():
    retry_causes = directive("proxy_next_upstream").split()
    assert {"error", "timeout", "http_502", "http_503", "http_504"}.issubset(retry_causes)
    assert "non_idempotent" not in retry_causes
    assert directive("proxy_next_upstream_tries") == "2"
    assert directive("proxy_next_upstream_timeout") not in {"0", "0s"}
    for name in ("proxy_connect_timeout", "proxy_read_timeout", "proxy_send_timeout"):
        assert re.fullmatch(r"[1-9]\d*(?:ms|s)", directive(name))


def test_http_keepalive_is_enabled_on_the_proxy_and_backend():
    assert int(directive("keepalive", upstream_body()).split()[0]) > 0
    assert directive("proxy_http_version") == "1.1"
    assert re.search(r'\bproxy_set_header\s+Connection\s+""\s*;', NGINX)
    handler = next(node for node in APP.body if isinstance(node, ast.ClassDef) and node.name == "Handler")
    protocol_values = [
        ast.literal_eval(node.value)
        for node in handler.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "protocol_version" for target in node.targets)
    ]
    assert protocol_values == ["HTTP/1.1"]
    string_constants = {node.value for node in ast.walk(handler) if isinstance(node, ast.Constant) and isinstance(node.value, str)}
    assert "Content-Length" in string_constants
    assert "X-Backend-Connection" in string_constants


def test_startup_waits_for_backend_health_and_probes_each_backend_locally():
    for name in ("backend1", "backend2"):
        assert SERVICES["nginx"]["depends_on"][name]["condition"] == "service_healthy"
        healthcheck = SERVICES[name]["healthcheck"]
        command = " ".join(str(part) for part in healthcheck["test"])
        assert "127.0.0.1:3000/healthz" in command
        assert int(healthcheck["retries"]) > 0
