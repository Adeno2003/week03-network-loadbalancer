#!/usr/bin/env python3
"""Execute Docker QA against this project's running topology; never tear it down."""
import collections
import datetime
import http.client
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parent
PORT = int(os.environ.get("LB_PORT", "8080"))
OUT = ROOT / "test-results"
REPORT = {"started_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
          "checks": [], "request_batches": {}, "probes": [], "cleanup_errors": [],
          "notes": ["Measured requests have no client-side retry.",
                    "Zero errors in this bounded GET test is not a universal uptime guarantee."]}
LINES, HELPERS, STATE = [], set(), {}


def emit(message):
    print(message, flush=True)
    LINES.append(message)


def command(*args, check=True, timeout=90):
    result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    if check and result.returncode:
        raise RuntimeError(f"{' '.join(args[:5])} failed: {result.stderr[-2500:]} {result.stdout[-1000:]}")
    return result


def compose(*args, **kwargs):
    return command("docker", "compose", *args, **kwargs)


def inspect(target):
    return json.loads(command("docker", "inspect", target).stdout)[0]


def service(name):
    ids = compose("ps", "-a", "-q", name).stdout.split()
    assert len(ids) == 1, f"Expected one {name} container, observed {ids}"
    return inspect(ids[0])


def check(name, action):
    emit(f"\nCHECK: {name}")
    try:
        detail = action()
        REPORT["checks"].append({"name": name, "status": "PASS", "detail": detail})
        emit(f"PASS: {name}")
    except Exception as error:
        REPORT["checks"].append({"name": name, "status": "FAIL", "error": str(error)})
        raise


def request(connection, path="/"):
    """One logical HTTP request. On error, close; never retry it."""
    result = {"path": path}
    started = time.monotonic()
    try:
        connection.request("GET", path, headers={"Cache-Control": "no-cache"})
        result["client_port"] = connection.sock.getsockname()[1]
        response = connection.getresponse()
        body = response.read()
        result.update(status=response.status, http_version=response.version,
                      server=response.getheader("X-Backend-ID"),
                      backend_connection=response.getheader("X-Backend-Connection"),
                      load_balancer=response.getheader("X-Load-Balancer"))
        result["body"] = json.loads(body)
        assert int(response.getheader("Content-Length")) == len(body), "Invalid Content-Length"
    except Exception as error:
        result["error"] = f"{type(error).__name__}: {error}"
        connection.close()
    result["elapsed_ms"] = round((time.monotonic() - started) * 1000, 2)
    return result


def probe(path, phase):
    connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=6)
    try:
        result = request(connection, path)
        REPORT["probes"].append({"phase": phase, **result})
        return result
    finally:
        connection.close()


def batch(label, count):
    rows = REPORT["request_batches"][label] = []
    connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=6)
    try:
        for number in range(1, count + 1):
            row = request(connection)
            rows.append(row)
            emit(f"{label} {number:02d}/{count}: HTTP {row.get('status', 'ERROR')} "
                 f"server={row.get('server')} connection={row.get('backend_connection')}")
    finally:
        connection.close()
    assert all(row.get("status") == 200 and not row.get("error") for row in rows), \
        f"{label} contains failed requests; inspect request_batches in runtime-report.json"
    assert all(row.get("load_balancer") == "nginx" for row in rows)
    assert all(row.get("body", {}).get("server") == row["server"] for row in rows)
    return rows


def counts(rows):
    return dict(collections.Counter(row["server"] for row in rows))


def balanced(rows, alternate=False):
    assert counts(rows) == {"backend1": len(rows) // 2, "backend2": len(rows) // 2}, counts(rows)
    if alternate:
        assert all(a["server"] != b["server"] for a, b in zip(rows, rows[1:])), "Not alternating"
    return counts(rows)


def wait_healthy(name, seconds=40):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        current = service(name)
        if current["State"].get("Running") and current["State"].get("Health", {}).get("Status") == "healthy":
            return current
        time.sleep(0.5)
    raise AssertionError(f"{name} did not become healthy within {seconds} seconds")


def nginx_unchanged():
    current = service("nginx")
    assert current["Id"] == STATE["nginx_id"], "Nginx container was replaced"
    assert current["State"]["StartedAt"] == STATE["nginx_started"], "Nginx was restarted"


def wait_both(phase, seconds=20):
    seen = set()
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        result = probe("/", phase)
        assert result.get("status") == 200 and not result.get("error"), result
        seen.add(result["server"])
        if seen == {"backend1", "backend2"}:
            # Explicit recovery warm-ups are separate from the measured batches.
            for _ in range(4):
                result = probe("/", phase + "_warmup")
                assert result.get("status") == 200 and not result.get("error"), result
            return
        time.sleep(0.25)
    raise AssertionError(f"Both backends did not return within {seconds}s; observed {seen}")


def versions():
    version = command("docker", "version", "--format", "{{.Server.Version}}").stdout.strip()
    assert int(version.split(".")[0]) >= 28, "Docker Engine28+ is required for isolated gateway mode"
    compose_version = compose("version", "--short").stdout.strip()
    STATE["config"] = json.loads(compose("config", "--format", "json").stdout)
    REPORT["environment"] = {"docker_engine": version, "compose": compose_version,
                             "host_port": PORT, "project": STATE["config"].get("name")}
    return REPORT["environment"]


def syntax():
    compose("config", "--quiet")
    for name in ("backend1", "backend2", "nginx"):
        wait_healthy(name)
    result = compose("exec", "-T", "nginx", "nginx", "-t")
    return {"compose": "valid", "nginx": (result.stdout + result.stderr).strip()}


def topology():
    config = STATE["config"]
    assert set(config["services"]) == {"nginx", "backend1", "backend2"}
    public = config["networks"]["public_subnet"]["name"]
    private = config["networks"]["private_subnet"]["name"]
    STATE.update(public=public, private=private)
    nginx = service("nginx")
    STATE.update(nginx_id=nginx["Id"], nginx_started=nginx["State"]["StartedAt"],
                 nginx_public_ip=nginx["NetworkSettings"]["Networks"][public]["IPAddress"])
    assert set(nginx["NetworkSettings"]["Networks"]) == {public, private}
    bindings = nginx["HostConfig"]["PortBindings"]
    assert bindings == {"80/tcp": [{"HostIp": "127.0.0.1", "HostPort": str(PORT)}]}, bindings
    private_net = json.loads(command("docker", "network", "inspect", private).stdout)[0]
    assert private_net["Internal"] is True
    assert private_net["Options"].get("com.docker.network.bridge.gateway_mode_ipv4") == "isolated"
    info = {}
    for name in ("backend1", "backend2"):
        current = service(name)
        assert set(current["NetworkSettings"]["Networks"]) == {private}
        assert not current["HostConfig"].get("PortBindings"), f"{name} publishes host ports"
        info[name] = {"id": current["Id"], "ip": current["NetworkSettings"]["Networks"][private]["IPAddress"],
                      "image": current["Image"]}
    STATE["backends"] = info
    return {"public": public, "private": private, "bindings": bindings, "backends": info}


def health():
    live = probe("/healthz", "gateway_liveness")
    ready = probe("/readyz", "backend_readiness")
    assert live.get("status") == 200 and live.get("body", {}).get("component") == "nginx", live
    assert ready.get("status") == 200 and ready.get("server") in {"backend1", "backend2"}, ready
    return {"liveness": 200, "backend_readiness": 200}


def distribution():
    STATE["initial"] = batch("round_robin", 10)
    return balanced(STATE["initial"], alternate=True)


def reuse():
    rows = STATE["initial"]
    ports = {row.get("client_port") for row in rows}
    assert len(ports) == 1 and None not in ports, "Frontend TCP connection was not reused"
    tokens = {name: {row.get("backend_connection") for row in rows if row["server"] == name}
              for name in ("backend1", "backend2")}
    assert all(len(values) == 1 and None not in values for values in tokens.values()), tokens
    assert all(row.get("http_version") == 11 for row in rows)
    return {"frontend_client_ports": sorted(ports),
            "upstream_connection_ids": {name: sorted(values) for name, values in tokens.items()}}


def failover():
    try:
        compose("stop", "-t", "1", "backend1")
        rows = batch("backend1_stopped", 25)
        assert counts(rows) == {"backend2": 25}, counts(rows)
        return {"requests": 25, "errors": 0, "distribution": counts(rows)}
    finally:
        compose("start", "backend1")
        wait_healthy("backend1")


def recovery():
    wait_both("restart_recovery")
    rows = batch("restart_recovered", 10)
    nginx_unchanged()
    return {"distribution": balanced(rows), "nginx_not_restarted": True}


def tcp_error(address, port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(1.5)
        return sock.connect_ex((address, port))


def host_boundary():
    results = []
    for address, port in [("127.0.0.1", value) for value in (3000, 3001, 3002)] + [
            (value["ip"], 3000) for value in STATE["backends"].values()]:
        error = tcp_error(address, port)
        results.append({"address": address, "port": port, "connect_error": error})
        assert error != 0, f"Unexpected direct listener reachable at {address}:{port}"
    return results


def helper(network, image, *program, ip=None):
    name = "week03-qa-" + uuid.uuid4().hex[:12]
    HELPERS.add(name)
    args = ["docker", "run", "-d", "--rm", "--name", name, "--network", network,
            "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
            "--pids-limit", "32", "--memory", "64m", "--label", "week03.qa=temporary"]
    if ip:
        args += ["--ip", ip]
    command(*args, image, *program)
    return name


def remove_helper(name):
    result = command("docker", "rm", "-f", name, check=False, timeout=30)
    if result.returncode and "No such container" not in result.stderr:
        raise RuntimeError(f"Could not clean helper {name}: {result.stderr.strip()}")
    HELPERS.discard(name)


def container_tcp(container, address, port):
    code = "import socket,sys;s=socket.socket();s.settimeout(1.5);print(s.connect_ex((sys.argv[1],int(sys.argv[2]))));s.close()"
    return int(command("docker", "exec", container, "python", "-c", code, address, str(port)).stdout.strip())


def peer_boundaries():
    name = helper(STATE["public"], STATE["backends"]["backend1"]["image"],
                  "python", "-m", "http.server", "9000", "--bind", "0.0.0.0")
    try:
        peer_ip = inspect(name)["NetworkSettings"]["Networks"][STATE["public"]]["IPAddress"]
        url = f"http://{peer_ip}:9000/"
        for attempt in range(15):
            ready = compose("exec", "-T", "nginx", "wget", "-q", "-T", "2", "-O", "/dev/null", url, check=False)
            if ready.returncode == 0:
                break
            time.sleep(0.2)
        else:
            raise AssertionError("Public peer listener did not pass the Nginx positive control")
        code = ("import urllib.request,json,sys;"
                "r=urllib.request.build_opener(urllib.request.ProxyHandler({})).open(sys.argv[1],timeout=3);"
                "assert r.status==200;assert json.load(r)['component']=='nginx';print('HTTP200')")
        result = command("docker", "exec", name, "python", "-c", code,
                         f"http://{STATE['nginx_public_ip']}/healthz")
        boundaries = []
        for backend, details in STATE["backends"].items():
            inbound = container_tcp(name, details["ip"], 3000)
            outbound = container_tcp(details["id"], peer_ip, 9000)
            assert inbound != 0 and outbound != 0, f"Cross-tier access succeeded for {backend}"
            boundaries.append({"backend": backend, "public_to_private_error": inbound,
                               "private_to_public_error": outbound})
        return {"peer_to_gateway": result.stdout.strip(), "gateway_to_peer": "HTTP200",
                "boundaries": boundaries}
    finally:
        remove_helper(name)


def recreate_dns():
    old = service("backend1")
    old_ip = old["NetworkSettings"]["Networks"][STATE["private"]]["IPAddress"]
    holder = None
    try:
        compose("stop", "-t", "1", "backend1")
        compose("rm", "-f", "backend1")
        holder = helper(STATE["private"], old["Image"], "python", "-c",
                        "import time;time.sleep(120)", ip=old_ip)
        compose("up", "-d", "--no-deps", "backend1")
        current = wait_healthy("backend1")
        new_ip = current["NetworkSettings"]["Networks"][STATE["private"]]["IPAddress"]
        assert current["Id"] != old["Id"] and new_ip != old_ip
        wait_both("changed_ip_recovery")
        rows = batch("changed_ip_recovered", 10)
        balanced(rows)
        assert all(row["body"]["hostname"] == current["Config"]["Hostname"]
                   for row in rows if row["server"] == "backend1")
        nginx_unchanged()
        return {"old_ip": old_ip, "new_ip": new_ip, "old_id": old["Id"],
                "new_id": current["Id"], "distribution": counts(rows), "nginx_not_restarted": True}
    finally:
        try:
            if holder:
                remove_helper(holder)
        finally:
            # Restore the service even if helper cleanup itself encounters an error.
            compose("up", "-d", "--no-deps", "backend1")
            wait_healthy("backend1")


def main():
    cases = [("docker_and_compose_versions", versions), ("configuration_syntax", syntax),
             ("network_membership_and_ports", topology), ("liveness_and_readiness", health),
             ("ten_request_round_robin", distribution), ("frontend_and_upstream_keepalive", reuse),
             ("single_backend_failover", failover), ("restarted_backend_recovery", recovery),
             ("host_network_boundary", host_boundary), ("public_private_peer_boundaries", peer_boundaries),
             ("changed_ip_dns_recovery", recreate_dns)]
    try:
        for name, action in cases:
            check(name, action)
        REPORT["overall"] = "PASS"
    except Exception as error:
        REPORT.update(overall="FAIL", error=f"{type(error).__name__}: {error}")
        emit("FAIL: " + REPORT["error"])
    finally:
        for name in list(HELPERS):
            try:
                remove_helper(name)
            except Exception as error:
                REPORT["cleanup_errors"].append(str(error))
                REPORT["overall"] = "FAIL"
        REPORT["finished_at_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        OUT.mkdir(exist_ok=True)
        (OUT / "runtime-report.json").write_text(json.dumps(REPORT, indent=2) + "\n", encoding="utf-8")
        (OUT / "runtime-evidence.txt").write_text("\n".join(LINES) + "\n", encoding="utf-8")
    return 0 if REPORT.get("overall") == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
