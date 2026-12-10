"""Exercise check records against two local backends or the Compose proxy."""
import argparse
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import ExitStack
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def request(url, path, token=None, payload=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode()
    try:
        response = urlopen(Request(url + path, data=data, headers=headers,
                                   method="PUT" if data else "GET"), timeout=3)
    except HTTPError as error:
        response = error
    with response:
        body = response.read()
        return response.status, json.loads(body) if body else {}


def wait_until(check, description):
    until = time.monotonic() + 20
    while time.monotonic() < until:
        try:
            if check():
                return
        except (OSError, URLError):
            pass
        time.sleep(0.5)
    raise AssertionError(description)


def verify(write_url, read_url, alice, bob, stop, start):
    record = "/api/checks/" + secrets.token_hex(8)
    first = {"note": "Failover test"}
    assert request(read_url, record)[0] == 401
    assert request(read_url, record, "invalid")[0] == 401
    assert request(write_url, record, alice, {"note": ""})[0] == 400
    assert request(write_url, record, alice, first)[0] == 200
    assert request(write_url, record, alice, first)[0] == 200
    assert request(read_url, record, alice)[1]["note"] == first["note"]
    assert request(read_url, record, bob)[0] == 404
    assert request(write_url, record, bob, {"note": "Bob's record"})[0] == 200
    assert request(read_url, record, bob)[1]["note"] == "Bob's record"
    print("PASS authentication, validation, idempotent writes, and owner isolation")

    stop()
    try:
        status, result = request(read_url, record, alice)
        assert status == 200 and result["server"] == "backend2"
        assert result["note"] == first["note"]
        updated = {"note": "Updated during outage"}
        assert request(read_url, record, alice, updated)[0] == 200
        print("PASS backend2 reads and updates the record during backend1 outage")
    finally:
        start()

    def recovered():
        status, result = request(write_url, record, alice)
        return status == 200 and result["server"] == "backend1" and result["note"] == updated["note"]

    wait_until(recovered, "Backend1 did not serve the updated record after recovery")
    print("PASS backend1 serves the updated record after restart")


def verify_local():
    with tempfile.TemporaryDirectory() as folder, ExitStack() as stack:
        tokens = [secrets.token_hex(24), secrets.token_hex(24)]
        urls = {}
        configs = {}
        children = {}
        for index in (1, 2):
            with socket.socket() as listener:
                listener.bind(("127.0.0.1", 0))
                port = listener.getsockname()[1]
            urls[index] = f"http://127.0.0.1:{port}"
            configs[index] = dict(os.environ, PORT=str(port), SERVER_ID=f"backend{index}",
                                  CHECKS_DB=str(Path(folder) / "checks.sqlite3"),
                                  CHECKS_TOKEN_ALICE=tokens[0], CHECKS_TOKEN_BOB=tokens[1])

        def stop(index):
            child = children.pop(index, None)
            if child:
                child.terminate()
                try:
                    child.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()

        def start(index):
            children[index] = subprocess.Popen(
                [sys.executable, str(Path(__file__).with_name("app.py"))],
                env=configs[index], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            wait_until(lambda: request(urls[index], "/healthz")[0] == 200,
                       f"Backend {index} did not start")

        for index in (1, 2):
            stack.callback(stop, index)
            start(index)
        verify(urls[1], urls[2], *tokens, lambda: stop(1), lambda: start(1))


def verify_compose(url):
    backends = {request(url, "/healthz")[1]["server"] for _ in range(10)}
    assert backends == {"backend1", "backend2"}
    for backend in backends:
        container = subprocess.check_output(["docker", "compose", "ps", "-q", backend], text=True).strip()
        ports = json.loads(subprocess.check_output(
            ["docker", "inspect", "--format", "{{json .NetworkSettings.Ports}}", container], text=True))
        assert not any((ports or {}).values()), f"{backend} publishes a host port"
    print("PASS Nginx health, distribution, and private backend ports")
    verify(url, url, os.environ["CHECKS_TOKEN_ALICE"], os.environ["CHECKS_TOKEN_BOB"],
           lambda: subprocess.run(["docker", "compose", "stop", "backend1"], check=True),
           lambda: subprocess.run(["docker", "compose", "up", "-d", "--no-deps",
                                   "--wait", "--wait-timeout", "30", "backend1"], check=True))


    record = "/api/checks/" + secrets.token_hex(8)
    saved = {"note": "Retained across container replacement"}
    token = os.environ["CHECKS_TOKEN_ALICE"]
    assert request(url, record, token, saved)[0] == 200
    subprocess.run(
        ["docker", "compose", "up", "-d", "--force-recreate", "--wait",
         "--wait-timeout", "90"],
        check=True,
    )
    wait_until(lambda: request(url, record, token)[1].get("note") == saved["note"],
               "Saved record was missing after Compose container replacement")
    print("PASS named volume retains the record after all containers are replaced")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compose-url", help="Nginx URL for a running Compose stack")
    args = parser.parse_args()
    if args.compose_url:
        verify_compose(args.compose_url)
    else:
        verify_local()
