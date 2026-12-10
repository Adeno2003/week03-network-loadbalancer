"""Reproduce the existing internal-bridge host-reachability gap in Docker.

This executes the unmodified pre-revision topology, then removes only its own
Compose project. Run it BEFORE starting the corrected topology: both snapshots
intentionally use the same subnet ranges. A positive direct-host response is
the observed baseline finding, not the intended final application's behavior.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "audit" / "pre-revision"
OUTPUT = ROOT / "test-results"
PROJECT = "week03baseline"
SOURCE_COMMIT = "5e7493c077bb8fd37daec659ea37eb33f3103243"
COMPOSE = ["docker", "compose", "-p", PROJECT, "-f", str(SNAPSHOT / "docker-compose.yml")]


def command(arguments, *, timeout=180):
    result = subprocess.run(arguments, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        raise RuntimeError(
            f"Command failed with exit {result.returncode}: {' '.join(arguments)}\n"
            + result.stdout[-12000:] + result.stderr[-12000:]
        )
    return result.stdout.strip()


def main() -> int:
    OUTPUT.mkdir(exist_ok=True)
    raw_nginx = (SNAPSHOT / "nginx.conf").read_text(encoding="utf-8")
    nginx = re.sub(r"#.*", "", raw_nginx)
    app_source = (SNAPSHOT / "app.py").read_text(encoding="utf-8")
    report = {
        "source_commit": SOURCE_COMMIT,
        "snapshot": "audit/pre-revision",
        "project": PROJECT,
        "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "not_completed",
        "note": "Existing source is executed unchanged; only the dedicated baseline Compose project is cleaned up.",
        "source_sha256": {
            name: hashlib.sha256((SNAPSHOT / name).read_bytes()).hexdigest()
            for name in ("docker-compose.yml", "nginx.conf", "app.py", "Dockerfile")
        },
        "source_findings": {
            "runtime_upstream_resolve_configured": bool(re.search(r"\bserver\s+[^;]+\sresolve\b", nginx)),
            "shared_upstream_zone_configured": bool(re.search(r"\bzone\s+", nginx)),
            "explicit_resolver_configured": bool(re.search(r"\bresolver\s+", nginx)),
            "backend_explicit_http_1_1": bool(re.search(r'protocol_version\s*=\s*[\'\"]HTTP/1\.1[\'\"]', app_source)),
            "interpretation": "The existing code lacks runtime DNS configuration and inherits BaseHTTPRequestHandler's HTTP/1.0 default. These are source findings; no DNS-change outage or exploit is claimed by this check.",
        },
    }
    failure = None
    cleanup_failure = None
    try:
        report["docker_engine_version"] = command(["docker", "version", "--format", "{{.Server.Version}}"])
        report["compose_version"] = command(["docker", "compose", "version", "--short"])
        print("Starting the preserved baseline in Compose project week03baseline.", flush=True)
        report["startup_output"] = command(COMPOSE + ["up", "--build", "-d", "--wait", "--wait-timeout", "120"], timeout=300)
        container_id = command(COMPOSE + ["ps", "-q", "backend1"])
        if not container_id:
            raise RuntimeError("Baseline backend1 container was not found.")
        container = json.loads(command(["docker", "inspect", container_id]))[0]
        if container.get("Config", {}).get("Labels", {}).get("com.docker.compose.project") != PROJECT:
            raise RuntimeError("Refusing to inspect a container outside the baseline project.")
        private_names = [name for name in container["NetworkSettings"]["Networks"] if name.endswith("_private_subnet")]
        if len(private_names) != 1:
            raise RuntimeError("Expected exactly one baseline private network.")
        private_name = private_names[0]
        ip = container["NetworkSettings"]["Networks"][private_name]["IPAddress"]
        network = json.loads(command(["docker", "network", "inspect", private_name]))[0]
        report["backend_host_port_bindings"] = container["HostConfig"].get("PortBindings") or {}
        report["private_network"] = {
            "name": private_name,
            "driver": network["Driver"],
            "internal": network["Internal"],
            "options": network.get("Options") or {},
            "ipam": network["IPAM"]["Config"],
        }
        url = f"http://{ip}:3000/healthz"
        print(f"Probing the backend directly from the native Docker host: {url}", flush=True)
        # Do not allow HTTP_PROXY to turn a direct-boundary check into a proxy request.
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(url, timeout=5) as response:
            payload = json.loads(response.read().decode("utf-8"))
            report["direct_host_probe"] = {
                "url": url,
                "status": response.status,
                "http_version": response.version,
                "body": payload,
            }
        if report["direct_host_probe"]["status"] != 200 or payload.get("server") != "backend1":
            raise RuntimeError("The direct-host probe did not reproduce the expected backend1 HTTP 200.")
        if report["backend_host_port_bindings"]:
            raise RuntimeError("Baseline unexpectedly publishes backend ports; this would invalidate the isolated-bridge comparison.")
        report["status"] = "expected_baseline_gap_reproduced"
        print("BASELINE FINDING REPRODUCED: direct host-to-backend HTTP 200 despite no backend port publishing.", flush=True)
    except Exception as error:
        failure = f"{type(error).__name__}: {error}"
        report["status"] = "baseline_check_failed"
        report["error"] = failure
        print(f"Baseline check failed: {failure}", file=sys.stderr, flush=True)
    finally:
        try:
            report["container_logs"] = command(COMPOSE + ["logs", "--no-color", "--tail", "100"], timeout=30)
        except Exception as error:
            report["log_collection_error"] = str(error)
        try:
            print("Cleaning up only Compose project week03baseline.", flush=True)
            report["cleanup_output"] = command(COMPOSE + ["down", "--remove-orphans"], timeout=60)
            report["cleanup_success"] = True
        except Exception as error:
            cleanup_failure = f"{type(error).__name__}: {error}"
            report["cleanup_success"] = False
            report["cleanup_error"] = cleanup_failure
            report["status"] = "baseline_cleanup_failed"
        (OUTPUT / "baseline-network.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        lines = [
            "Existing topology baseline audit",
            f"Source commit: {SOURCE_COMMIT}",
            f"Observed UTC: {report['observed_at_utc']}",
            f"Docker Engine: {report.get('docker_engine_version', 'unavailable')}",
            f"Result: {report['status']}",
            f"Dedicated project cleanup succeeded: {report.get('cleanup_success', False)}",
        ]
        if "direct_host_probe" in report:
            probe = report["direct_host_probe"]
            lines.extend([
                f"Direct host probe: {probe['url']} -> HTTP {probe['status']}",
                f"Returned backend: {probe['body'].get('server')}",
                f"Backend response protocol: HTTP/{probe['http_version'] // 10}.{probe['http_version'] % 10}",
                f"Backend published ports: {report['backend_host_port_bindings']}",
                "Interpretation: internal:true alone did not prevent this native Docker host reaching the backend IP.",
            ])
        if failure:
            lines.append("Error: " + failure)
        if cleanup_failure:
            lines.append("Cleanup error: " + cleanup_failure)
        lines.append("Runtime DNS and protocol source findings are recorded separately in baseline-network.json.")
        (OUTPUT / "baseline-network.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 1 if failure or cleanup_failure else 0


if __name__ == "__main__":
    raise SystemExit(main())
