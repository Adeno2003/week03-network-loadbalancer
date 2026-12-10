"use strict";

(() => {
  const byId = (id) => document.getElementById(id);
  const actionButtons = ["send-ten", "send-one", "check-health"].map(byId);
  let busy = false;

  function setBusy(value) {
    busy = value;
    actionButtons.forEach((button) => { button.disabled = value; });
    byId("traffic").setAttribute("aria-busy", String(value));
  }

  async function request(path) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 8000);
    try {
      const response = await fetch(path, {
        method: "GET",
        cache: "no-store",
        headers: { Accept: "application/json" },
        signal: controller.signal,
      });
      const text = await response.text();
      let data;
      try {
        data = text ? JSON.parse(text) : {};
      } catch {
        data = { error: "The server returned a response that was not JSON.", response_preview: text.slice(0, 240) };
      }
      return {
        status: response.status,
        ok: response.ok,
        data,
        gateway: response.headers.get("X-Load-Balancer"),
        backend: response.headers.get("X-Backend-ID"),
        connection: response.headers.get("X-Backend-Connection"),
      };
    } catch (error) {
      return {
        status: 0,
        ok: false,
        data: { error: error.name === "AbortError" ? "The request timed out after 8 seconds." : "Could not reach the gateway. Check that Docker Compose is running." },
        gateway: null,
        backend: null,
        connection: null,
      };
    } finally {
      clearTimeout(timer);
    }
  }

  function displayResponse(path, result) {
    const badge = byId("response-status");
    badge.textContent = result.status ? String(result.status) : "NETWORK";
    badge.className = `http-badge ${result.ok ? "success" : "danger"}`;
    byId("response-request").textContent = `GET ${path}`;
    byId("response-body").textContent = JSON.stringify(result.data, null, 2);
    byId("response-gateway").textContent = result.gateway || "Not returned";
    byId("response-backend").textContent = result.backend || "Not returned";
    byId("response-connection").textContent = result.connection || "Not returned";
    byId("response-summary").textContent = result.ok
      ? "The gateway returned a successful HTTP response."
      : result.data?.error || `The gateway returned HTTP ${result.status}. Inspect the response and container logs.`;
  }

  function addRow(number, result, validBackend) {
    const row = document.createElement("tr");
    row.dataset.server = validBackend ? result.data.server : "unknown";
    row.dataset.status = String(result.status);
    const fields = [
      String(number).padStart(2, "0"),
      result.status ? String(result.status) : "Error",
      validBackend ? result.data.server : "Not received",
      typeof result.data?.hostname === "string" ? result.data.hostname : "Not received",
      result.connection || "Not returned",
    ];
    fields.forEach((value, index) => {
      const cell = document.createElement("td");
      if (index === 1) {
        const status = document.createElement("span");
        status.className = `request-code ${result.ok && validBackend ? "success" : "danger"}`;
        status.textContent = value;
        cell.append(status);
      } else {
        cell.textContent = value;
      }
      row.append(cell);
    });
    byId("request-rows").append(row);
  }

  function updateCounts(counts, size) {
    for (const name of ["backend1", "backend2"]) {
      byId(`${name}-count`).textContent = String(counts[name]);
      byId(`${name}-share`).max = size;
      byId(`${name}-share`).value = counts[name];
    }
  }

  async function runBatch(size) {
    if (busy) return;
    setBusy(true);
    const counts = { backend1: 0, backend2: 0 };
    let succeeded = 0;
    let failed = 0;
    byId("request-rows").replaceChildren();
    byId("empty-ledger").hidden = true;
    byId("request-count").textContent = "0 requests";
    updateCounts(counts, size);
    byId("app-status").textContent = `Sending ${size} sequential request${size === 1 ? "" : "s"}.`;
    try {
      for (let index = 0; index < size; index += 1) {
        byId("batch-summary").textContent = `Sending request ${index + 1} of ${size}…`;
        const result = await request("/");
        const validBackend = result.data !== null && ["backend1", "backend2"].includes(result.data.server);
        if (result.status === 200 && validBackend) {
          succeeded += 1;
          counts[result.data.server] += 1;
        } else {
          failed += 1;
        }
        displayResponse("/", result);
        addRow(index + 1, result, validBackend);
        updateCounts(counts, size);
        byId("request-count").textContent = `${index + 1} request${index ? "s" : ""}`;
      }
      byId("batch-summary").textContent = `${succeeded} succeeded · ${failed} failed · backend1: ${counts.backend1} · backend2: ${counts.backend2}`;
      byId("batch-summary").classList.toggle("has-errors", failed > 0);
      byId("app-status").textContent = failed
        ? `Batch finished with ${failed} failed or unexpected response${failed === 1 ? "" : "s"}. Inspect the response panel and container logs.`
        : `Completed ${size} request${size === 1 ? "" : "s"}. All returned HTTP 200 with a valid backend ID.`;
    } catch (error) {
      byId("app-status").textContent = "The batch could not finish. Reload the page and check that the gateway is running.";
      byId("batch-summary").textContent = `${succeeded} succeeded · ${failed} failed before the batch stopped.`;
      byId("batch-summary").classList.add("has-errors");
    } finally {
      setBusy(false);
    }
  }

  async function checkHealth() {
    if (busy) return;
    setBusy(true);
    byId("app-status").textContent = "Checking the gateway health endpoint.";
    try {
      const result = await request("/healthz");
      displayResponse("/healthz", result);
      const healthy = result.status === 200 && result.data && result.data.status === "ok";
      const badge = byId("health-status");
      badge.textContent = healthy ? "200 OK" : result.status ? `HTTP ${result.status}` : "Unavailable";
      badge.className = `health-badge ${healthy ? "success" : "danger"}`;
      byId("health-description").textContent = healthy
        ? "Nginx is responding. This checks the gateway process, not the health of every backend."
        : "The expected gateway health response was not received. Inspect the response panel and container logs.";
      byId("app-status").textContent = healthy ? "Gateway check completed: HTTP 200." : "Gateway health check failed.";
    } catch (error) {
      byId("app-status").textContent = "Could not complete the health check. Reload the page and try again.";
    } finally {
      setBusy(false);
    }
  }

  byId("send-ten").addEventListener("click", () => { void runBatch(10); });
  byId("send-one").addEventListener("click", () => { void runBatch(1); });
  byId("check-health").addEventListener("click", () => { void checkHealth(); });
  // Deliberately no initial fetch or polling: the user controls every test request.
})();
