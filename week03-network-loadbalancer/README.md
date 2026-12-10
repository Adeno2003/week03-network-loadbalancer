# Week 03 — Network Isolation and Load Balancing

A Docker Compose application with **one Nginx gateway and two private Python backends**. Nginx distributes stateless requests using round-robin, retries eligible upstream failures, and discovers backend address changes through Docker DNS. The dashboard displays actual backend IDs, HTTP responses, and connection identifiers.

**Submission option:** N/A - Local Docker Topology. Use [the video script](docs/VIDEO_SCRIPT.md) to record your own 5–7 minute screen-and-webcam demonstration, then add its URL to [the submission template](docs/SUBMISSION.md).

## 1. Start the project

Requirements: **Docker Engine 28 or later**, Docker Compose v2 or later, and Linux containers. On Windows, start Docker Desktop and check the **Server** version using `docker version`. Host Python is needed only for the optional QA scripts; the application runs in containers.

```powershell
git clone https://github.com/Adeno2003/week03-network-loadbalancer.git network-lab
cd network-lab/week03-network-loadbalancer
docker compose up --build -d --wait
docker compose ps
```

Open **http://127.0.0.1:8080/lab/**. Run remaining commands from this application directory, where `docker-compose.yml` is located.

Only the gateway is published: **127.0.0.1:8080 → Nginx port 80**. The loopback binding keeps this local demo off the machine's other network interfaces. If 8080 is occupied, set `LB_PORT` before startup and use that same value for the dashboard and QA. Choose different private subnet ranges before startup if these overlap an existing Docker/VPN network.

Stop the lab when finished:

```powershell
docker compose down
```

## 2. Topology and access boundaries

```mermaid
flowchart TB
    Host["Host browser or curl: 127.0.0.1:8080"]
    subgraph Public["public_subnet: 172.30.10.0/24"]
        Gateway["Nginx :80 — public and private interfaces"]
    end
    subgraph Private["private_subnet: 172.30.20.0/24 — internal, isolated gateway"]
        B1["backend1 :3000"]
        B2["backend2 :3000"]
    end
    Host --> Gateway
    Gateway --> B1
    Gateway --> B2
```

| Service | Public subnet | Private subnet | Published host port |
| --- | --- | --- | --- |
| `nginx` | Yes | Yes | `127.0.0.1:8080:80` by default |
| `backend1` | No | Yes | None |
| `backend2` | No | Yes | None |

Nginx alone joins both networks. Backend `expose: 3000` entries document container ports; they do not publish host ports. The private bridge uses `internal: true` and `com.docker.network.bridge.gateway_mode_ipv4: isolated`. Engine 28 introduced isolated gateway mode, removing the normal host-side private bridge address. This strengthens the boundary beyond an ordinary internal bridge. Docker/root administrators remain trusted because they can reconfigure networking. See [Docker network creation](https://docs.docker.com/reference/cli/docker/network/create/) and [gateway modes](https://docs.docker.com/engine/network/port-publishing/#gateway-modes).

### Endpoints

| Path | Purpose |
| --- | --- |
| `/lab/` | Dashboard served by Nginx; no automatic test requests. |
| `/` | Proxied JSON with `server`, `hostname`, `status`, and `path`. |
| `/healthz` | Local Nginx liveness; does not consume round-robin requests. |
| `/readyz` | Proxied backend health; verifies that an upstream can answer. |

The backends also expose `/healthz` internally for Docker healthchecks. Responses include `X-Backend-ID` and `X-Backend-Connection`; Nginx adds `X-Load-Balancer`.

## 3. Demonstrate the assignment

### Round-robin

With both backends healthy, click **Send 10 Requests**. In a quiet run, expect ten HTTP 200 responses alternating between IDs, with **5 responses each**. A single Nginx worker and equal upstream weights make this classroom test reproducible. Avoid other tabs sending requests during the count.

### Failover and recovery

```powershell
docker compose stop backend1
```

Send another batch. The remaining backend should serve all ten requests. Record the actual counts; this measures one specific safe-GET failure scenario.

```powershell
docker compose start backend1
docker compose ps
```

Wait for health and recovery, then repeat. Both IDs should return without restarting Nginx. Automated QA also recreates a backend with a deliberately changed private IP to test DNS refresh.

### Negative isolation checks

On Windows, use `curl.exe` to avoid PowerShell's older `curl` alias:

```powershell
curl.exe --connect-timeout 2 --max-time 3 http://127.0.0.1:3001/
curl.exe --connect-timeout 2 --max-time 3 http://127.0.0.1:3002/
docker compose ps
```

Those connections should fail. Backend `3000/tcp` entries are internal ports, not host mappings. Closed localhost ports alone do not establish the full boundary: QA also probes private backend IPs from the native Linux host and tests public/private container communication, with a positive gateway control.

### Health, browser, and logs

Click **Check Gateway Health** and open DevTools with **F12**. Inspect Network responses and the headers above; check Console for unexpected JavaScript errors. Show routing evidence with:

```powershell
docker compose logs --tail=20 nginx
```

Logs include client status, upstream addresses/statuses, and connection reuse fields. An internal connection failure followed by a successful retry can appear in logs while the client receives HTTP 200.

## 4. AI disclosure and actual corrections

**AI tool:** ChatGPT, including implementation and independent review agents. AI helped generate code, tests, corrections, and documentation. This does not claim the student made those changes without assistance.

The existing draft was preserved byte-for-byte in [`audit/pre-revision/`](audit/pre-revision/) from commit [`5e7493c077bb8fd37daec659ea37eb33f3103243`](https://github.com/Adeno2003/week03-network-loadbalancer/commit/5e7493c077bb8fd37daec659ea37eb33f3103243). Review identified these improvements:

| Earlier configuration | Current correction |
| --- | --- |
| An internal bridge still allowed native-host access by private IP. | Add isolated gateway mode and test private-IP reachability. |
| Nginx resolved backend names only at startup. | Add Docker DNS resolver, a shared upstream zone, and `resolve`. |
| Python used HTTP/1.0 despite proxy keepalive settings. | Use HTTP/1.1, response lengths, and connection IDs to verify reuse. |

The older `audit/initial-compose.yml` is an intentionally insecure comparison example. It is **not** presented as a newly discovered accidental flaw.

Read [the exact prompt appendix](docs/AI_PROMPTS.md) and [security/network audit](docs/SECURITY_AUDIT.md) for provenance and verification. Nginx's [upstream documentation](https://nginx.org/en/docs/http/ngx_http_upstream_module.html) explains round-robin, DNS resolution, and keepalive.

## 5. QA and evidence

Runtime QA contains **11 checks**, including **55 measured GET requests**: 10 initial round-robin, 25 with one backend stopped, 10 after restart, and 10 after changed-IP recreation. Readiness/recovery probes are recorded separately. Checks cover syntax, actual network membership/port bindings, health, connection reuse, failover, recovery, and boundaries. Failed measured requests are not hidden by client-side retries.

There are also **12 static configuration tests** and **2 Chromium browser tests**. Browser tests cover the UI, status codes, failover/recovery, runtime errors, and mobile layout.

<!-- QA_RESULTS_START -->
**All suites passed on December 9, 2026 (Pacific): 12 static tests, 11 Docker runtime checks, and 2 Chromium browser tests.** Evidence comes from [GitHub Actions run #8](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/48474636445) at commit [`51532f9`](https://github.com/Adeno2003/week03-network-loadbalancer/commit/51532f91e67ecda86f8c31ad8a0e0412b0d84f1a), using Docker Engine 29.4.2 and Compose 5.1.3.

- [x] Send ten sequential requests: **5 to each backend**, alternating, all HTTP 200.
- [x] Stop `backend1`: **25 of 25** measured GETs succeed through `backend2`, with no client retry.
- [x] Restart the backend: a new ten-request batch returns **5 to each** without restarting Nginx.
- [x] Recreate the backend at a changed private IP: traffic recovers **5/5**, with Nginx still running.
- [x] Reject direct host access: ports 3000/3001/3002 and both observed backend private IPs are blocked.
- [x] Reject public-only peer access to backends and private-backend access to that peer; gateway positive controls succeed.
- [x] Gateway `/healthz` and backend readiness `/readyz` return HTTP 200.
- [x] Verify HTTP headers and actual downstream/upstream connection reuse.
- [x] Run desktop and mobile Chromium checks: **40 backend GETs HTTP 200**, no unhandled JavaScript errors or failed network requests, and no mobile page overflow.

The **55 runtime GETs** and **40 browser GETs** are separate measured workloads. Readiness and recovery probes are recorded separately. See the [completed QA report](qa-results.md), [evidence index](docs/evidence/README.md), and [actual dashboard screenshot](docs/evidence/browser-balanced.png). The user's required screen-and-webcam video remains a separate deliverable.
<!-- QA_RESULTS_END -->

### Run checks yourself

After starting the topology, Windows users can run the standard-library Docker QA script:

```powershell
py -3 qa_test.py
```

QA deliberately stops/restarts and recreates `backend1`, then removes its temporary helper containers. Use this assignment's running topology. Reports go to **`test-results/runtime-report.json`** and **`test-results/runtime-evidence.txt`**.

For static/browser suites, create a local Python environment:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
.\.venv\Scripts\python -m pytest -v -m "not browser"
.\.venv\Scripts\python -m playwright install chromium
.\.venv\Scripts\python -m pytest -v -m browser
```

On macOS/Linux, use `python3` for QA and `.venv/bin/python` for the virtual environment. Keep Docker running for runtime/browser tests. Screenshots and generated reports go to `test-results/`; committed evidence is linked from the QA report. GitHub Actions runs the checks on a Linux Docker host and retains downloadable evidence.

## 6. Scope and submission

Nginx uses **passive** failure detection (`max_fails`, `fail_timeout`) and bounded retries. Docker health status does not actively update Nginx's upstream pool. Retries cannot guarantee recovery after every partially delivered response; see [Nginx proxy retry behavior](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_next_upstream).

Two backends support the measured backend-failure test. The single Nginx container and Docker host remain single points of failure. This local HTTP project does not implement TLS termination or a production cloud VPC. The assignment permits **N/A - Local Docker Topology**.

Your personal deliverable is the **5–7 minute screen-and-webcam recording**. Follow [VIDEO_SCRIPT.md](docs/VIDEO_SCRIPT.md), use actual results, and replace the placeholder in [SUBMISSION.md](docs/SUBMISSION.md) with your uploaded video URL.
