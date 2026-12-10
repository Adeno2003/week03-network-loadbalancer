"""Actual browser evidence against the running Compose topology, never mocks."""
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import time
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import expect, sync_playwright

pytestmark = pytest.mark.browser
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "test-results"
BASE = "http://127.0.0.1:" + os.environ.get("LB_PORT", "8080")


def compose(*args):
    return subprocess.run(["docker", "compose", *args], cwd=ROOT, capture_output=True,
                          text=True, check=True, timeout=45).stdout.strip()


@pytest.fixture
def browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        yield browser
        browser.close()


def new_page(browser, width=1440, height=1100):
    page = browser.new_page(viewport={"width": width, "height": height})
    errors, responses, failures = [], [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("requestfailed", lambda request: failures.append({"path": urlsplit(request.url).path,
                                                             "failure": request.failure}))

    def record(response):
        if response.request.resource_type == "fetch":
            responses.append({"path": urlsplit(response.url).path, "status": response.status,
                              "gateway": response.headers.get("x-load-balancer"),
                              "backend": response.headers.get("x-backend-id")})

    page.on("response", record)
    page.goto(BASE + "/lab/", wait_until="networkidle")
    expect(page.locator("#health-status")).to_have_text("Not checked")
    assert responses == [], "Loading the UI must not silently consume round-robin requests."
    return page, errors, responses, failures


def run_batch(page, expected):
    page.locator("#send-ten").click()
    expect(page.locator("#request-rows tr")).to_have_count(10, timeout=20000)
    expect(page.locator("#send-ten")).to_be_enabled(timeout=20000)
    expect(page.locator("#batch-summary")).to_contain_text("10 succeeded")
    expect(page.locator("#batch-summary")).to_contain_text("0 failed")
    rows = page.locator("#request-rows tr").evaluate_all(
        "rows => rows.map(row => ({server: row.dataset.server, status: row.dataset.status}))")
    assert all(row["status"] == "200" for row in rows)
    assert dict(Counter(row["server"] for row in rows)) == expected
    for server in ("backend1", "backend2"):
        expect(page.locator("#" + server + "-count")).to_have_text(str(expected.get(server, 0)))
    if len(expected) == 2:
        assert all(a["server"] != b["server"] for a, b in zip(rows, rows[1:]))
    return rows


def evidence(name, page, errors, responses, failures):
    OUT.mkdir(exist_ok=True)
    page.screenshot(path=str(OUT / (name + ".png")), full_page=True)
    (OUT / (name + ".json")).write_text(json.dumps({
        "browser": "Chromium", "unhandled_javascript_errors": errors,
        "failed_network_requests": failures, "http_responses": responses,
    }, indent=2), encoding="utf-8")


def wait_recovery():
    container_id = compose("ps", "-q", "backend1")
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        result = subprocess.run(["docker", "inspect", container_id], capture_output=True,
                                text=True, check=True, timeout=10)
        if json.loads(result.stdout)[0]["State"]["Health"]["Status"] == "healthy":
            time.sleep(3)  # allow the explicit two-second passive failure window to expire
            return
        time.sleep(0.5)
    raise AssertionError("backend1 did not recover after the browser failover test")


def test_browser_round_robin_failover_recovery_headers_and_console(browser):
    page, errors, responses, failures = new_page(browser)
    run_batch(page, {"backend1": 5, "backend2": 5})
    evidence("browser-balanced", page, errors, responses, failures)
    page.locator("#check-health").click()
    expect(page.locator("#health-status")).to_have_text("200 OK")
    expect(page.locator("#check-health")).to_be_enabled()
    compose("stop", "-t", "2", "backend1")
    try:
        run_batch(page, {"backend2": 10})
        evidence("browser-failover", page, errors, responses, failures)
    finally:
        compose("start", "backend1")
        wait_recovery()
    run_batch(page, {"backend1": 5, "backend2": 5})
    assert not errors, errors
    assert not failures, failures
    assert all(row["status"] == 200 for row in responses), responses
    assert all(row["gateway"] == "nginx" for row in responses), responses
    assert len([row for row in responses if row["path"] == "/"]) == 30
    evidence("browser-recovered", page, errors, responses, failures)
    page.close()


def test_mobile_dashboard_is_usable_without_horizontal_page_overflow(browser):
    page, errors, responses, failures = new_page(browser, width=390, height=844)
    run_batch(page, {"backend1": 5, "backend2": 5})
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert not errors, errors
    assert not failures, failures
    evidence("browser-mobile", page, errors, responses, failures)
    page.close()
