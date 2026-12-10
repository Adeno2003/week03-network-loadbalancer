# Week 03 — Verified QA results

**Result: PASS — 12 static tests, 11 runtime checks, and 2 Chromium browser tests.** All 55 measured runtime requests and 40 separate browser application requests returned HTTP 200. These are executed results, with the original machine-readable evidence linked below.

## Execution record

- **GitHub Actions run:** [48474636445](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/48474636445).
- **Tested commit:** [51532f91e67ecda86f8c31ad8a0e0412b0d84f1a](https://github.com/Adeno2003/week03-network-loadbalancer/commit/51532f91e67ecda86f8c31ad8a0e0412b0d84f1a).
- **Completed:** December 9, 2026, at 8:49 p.m. Pacific; `2026-12-10T04:49:55Z` in UTC.
- **Environment:** Linux CI runner, Docker Engine **29.4.2**, Docker Compose **5.1.3**, project `week03lab`, gateway `127.0.0.1:8080`.
- **Evidence:** [static JUnit results](docs/evidence/static-results.xml), [runtime JSON report](docs/evidence/runtime-report.json), and [browser JUnit results](docs/evidence/browser-results.xml). Both JUnit suites report zero failures, errors, or skipped tests.

The result applies to the tested commit and environment. A fresh local run is needed to confirm behavior on another machine.

## Completed assignment checklist

### 1. Load distribution

- [x] Send at least 10 consecutive requests through Nginx. The initial 10 alternated between backend IDs and split **5 / 5**.
- [x] Confirm real backend identity. Responses and the dashboard ledger recorded `backend1` or `backend2`; browser checks verified the displayed counters against actual responses.

### 2. Availability and failover

- [x] Stop `backend1`. All **25 measured requests** returned HTTP 200 from `backend2`, with **zero observed dropped requests or client-facing 502 responses**.
- [x] Start `backend1` again. It rejoined the pool automatically; the next measured batch split **5 / 5**, without restarting Nginx.
- [x] Replace the backend at a different IP. Service discovery recovered and another 10 requests split **5 / 5**, again without restarting Nginx.

### 3. Network boundary and isolation

- [x] Host connections to `127.0.0.1:3000`, `:3001`, and `:3002` failed.
- [x] Direct host connections to both actual private backend IPs on port 3000 also failed. This is stronger evidence than checking unused localhost ports alone.
- [x] Runtime inspection confirmed private-only backend membership and no backend host port bindings. Nginx alone joined both networks and published `127.0.0.1:8080`.
- [x] Public-to-private and private-to-public peer probes failed, while gateway reachability controls succeeded.

### 4. Browser and health checks

- [x] Gateway `/healthz` and proxied backend `/readyz` returned HTTP 200.
- [x] Browser requests had successful status codes and gateway/backend headers. The separate runtime connection check demonstrated HTTP/1.1 reuse.
- [x] Chromium recorded **zero unhandled JavaScript exceptions and zero failed network requests**. The 390-pixel mobile viewport had no horizontal page overflow.

## Eleven runtime checks

Every row passed. Full values and individual request records are in the [runtime report](docs/evidence/runtime-report.json); readable output is in [runtime-evidence.txt](docs/evidence/runtime-evidence.txt).

| Check | Observed evidence |
| --- | --- |
| Docker and Compose versions | Engine 29.4.2; Compose 5.1.3 |
| Configuration syntax | Compose validation and `nginx -t` succeeded |
| Network membership and ports | Backends private-only; only gateway port published |
| Liveness and readiness | Both endpoints returned 200 |
| Ten-request round-robin | Alternating IDs; 5 requests per backend |
| Frontend and upstream keepalive | One client connection; one reused upstream connection per backend |
| Single-backend failover | 25 / 25 successful requests to backend2 |
| Restarted-backend recovery | Both backends returned; 5 / 5 distribution |
| Host network boundary | All five localhost/private-IP connection attempts failed |
| Public/private peer boundaries | Forbidden paths failed; gateway controls returned 200 |
| Changed-IP DNS recovery | Backend1 moved from `172.30.20.2` to `172.30.20.4`; balanced traffic resumed |

### Measured request totals

| Phase | Backend1 | Backend2 | HTTP 200 | Errors |
| --- | ---: | ---: | ---: | ---: |
| Initial round-robin | 5 | 5 | 10 | 0 |
| Backend1 stopped | 0 | 25 | 25 | 0 |
| Backend1 restarted | 5 | 5 | 10 | 0 |
| Backend1 replaced at changed IP | 5 | 5 | 10 | 0 |
| **Total** | **15** | **40** | **55** | **0** |

These measured requests use **no client-side retry**. Nginx may retry an eligible request against another upstream. The report separately records **15 readiness/recovery probes**; those are excluded from the 55-request total. Recovery batches begin after their readiness condition is met, so they do not establish uninterrupted availability throughout every replacement operation.

## Reproduced audit finding

The original source at commit `5e7493c077bb8fd37daec659ea37eb33f3103243` was executed from the preserved `audit/pre-revision` snapshot. Its backends had no published ports and its private bridge used `internal: true`. Nevertheless, a direct host request to `http://172.30.20.3:3000/healthz` returned **HTTP 200**. See the [baseline JSON](docs/evidence/baseline-network.json) and [baseline terminal output](docs/evidence/baseline-network.txt).

The revised isolated gateway configuration blocked both direct private-IP probes. The baseline is an actual reproduced gap, separate from the older deliberately insecure teaching example. Baseline source inspection also identified missing dynamic upstream resolution and explicit backend HTTP/1.1. The final runtime checks verified changed-IP recovery and connection reuse; they do not claim a baseline DNS outage was reproduced. The [security audit](docs/SECURITY_AUDIT.md) explains these corrections.

## Browser evidence

| State | Screenshot | Recorded responses |
| --- | --- | --- |
| Balanced desktop | [View](docs/evidence/browser-balanced.png) | [JSON](docs/evidence/browser-balanced.json) |
| Backend1 stopped | [View](docs/evidence/browser-failover.png) | [JSON](docs/evidence/browser-failover.json) |
| Backend1 recovered | [View](docs/evidence/browser-recovered.png) | [JSON](docs/evidence/browser-recovered.json) |
| Mobile, 390 pixels wide | [View](docs/evidence/browser-mobile.png) | [JSON](docs/evidence/browser-mobile.json) |

Desktop JSON captures are cumulative: the recovered capture contains **30** application requests plus one gateway health request. The mobile capture adds **10** application requests. Therefore, there are **40 distinct browser application requests**, all 200, rather than the sum of every snapshot. These are separate from the 55 runtime requests.

## Interpretation and reproduction

[Nginx logs](docs/evidence/nginx-logs.txt) contain expected upstream connection failures during fault injection. Successful retry can produce a client-facing 200 despite an internal failed attempt. The [Compose status](docs/evidence/compose-status.txt) records the deployed services.

Zero observed errors in this bounded GET test are not a universal availability guarantee. Nginx uses passive failure detection; Docker health checks do not actively remove upstreams. One Nginx container and one host remain single points of failure. Docker/root administrators are trusted, and this local HTTP demonstration does not provide TLS.

To reproduce, follow [README.md](README.md), start the stack with `docker compose up --build -d --wait`, then run `py -3 qa_test.py` on Windows or `python3 qa_test.py` on Linux/macOS. Fresh reports go to `test-results/`. The README also gives static and browser test commands.

The required **5–7 minute screen-and-webcam recording still needs to be made by the student**. Use the [video script](docs/VIDEO_SCRIPT.md) and replace the video placeholder in the [submission template](docs/SUBMISSION.md) with the actual uploaded recording.
