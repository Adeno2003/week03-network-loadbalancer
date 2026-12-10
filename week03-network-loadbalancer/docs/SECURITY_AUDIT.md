# Network configuration audit and corrections

**Review date:** December 9, 2026. **Scope:** the Week 03 local Docker Compose topology, Nginx routing, and Python backend protocol behavior.

ChatGPT reviewed the existing repository and preserved its working configuration from [commit `5e7493c`](https://github.com/Adeno2003/week03-network-loadbalancer/tree/5e7493c077bb8fd37daec659ea37eb33f3103243/week03-network-loadbalancer) in [audit/pre-revision](../audit/pre-revision). The corrections below address omissions in that actual source. They are not claimed to have been discovered or patched independently by the student.

**Verification completed:** [GitHub Actions run 48474636445](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/48474636445) passed on December 9, 2026 Pacific, testing commit [`51532f9`](https://github.com/Adeno2003/week03-network-loadbalancer/commit/51532f91e67ecda86f8c31ad8a0e0412b0d84f1a). The saved evidence contains [12 passing static tests](evidence/static-results.xml), [11 passing Docker runtime checks](evidence/runtime-report.json), and [2 passing Chromium tests](evidence/browser-results.xml). Runtime execution used Docker Engine **29.4.2** and Compose **5.1.3** on the CI host.

## What the existing configuration already did correctly

The preserved Compose file published no backend ports, attached both backends only to the private bridge, and attached Nginx to both networks. Its upstream used service names, equal-weight round-robin, connection timeouts, and retry rules. These verified source properties were retained.

The older [audit/initial-compose.yml](../audit/initial-compose.yml) is explicitly labeled an **intentionally insecure comparison example**. Its published backend ports and flat networking were written for illustration after the earlier starter. They are not presented as surprise defects discovered in the actual pre-revision deployment. That comparison file is not used by the baseline runner or the final topology.

## Finding 1 — Internal networking did not exclude the native Docker host

**Before:** [the real earlier Compose file](../audit/pre-revision/docker-compose.yml) used `internal: true`, but no isolated gateway mode. An internal bridge ordinarily has a host-side address. Docker documents that the native Docker host can reach container IPs on such a network, even when no backend ports are published. A failed `localhost:3001` request alone therefore does not prove the stronger host boundary. [Docker network-create documentation](https://docs.docker.com/reference/cli/docker/network/create/) describes this distinction.

**Correction:** the final private bridge additionally sets `com.docker.network.bridge.gateway_mode_ipv4: isolated`. Docker Engine 28.0 introduced this mode for internal networks; it omits the usual host-side bridge address. Backends remain private-only and have no `ports` entries. The gateway publishes only `127.0.0.1:8080:80` by default, limiting the classroom service to the local machine. See [Docker port publishing](https://docs.docker.com/engine/network/port-publishing/) and [Engine 28 release notes](https://docs.docker.com/engine/release-notes/28/).

**Observed evidence:** [baseline_check.py](../audit/baseline_check.py) ran the unchanged old topology. Its [saved baseline result](evidence/baseline-network.json) records **HTTP 200** from `http://172.30.20.3:3000/healthz` on the native host, despite empty backend host-port bindings. The old bridge retained gateway `172.30.20.1`. The [corrected runtime results](evidence/runtime-report.json) show connections blocked to localhost ports 3000/3001/3002 and both private backend IPs. A public-only peer could reach Nginx with HTTP 200 but could not reach either backend; backend-to-public-peer connections were also blocked. Successful gateway-to-peer traffic verified the peer listener was working.

## Finding 2 — Service names were resolved only during Nginx startup

**Before:** the old upstream named `backend1:3000` and `backend2:3000`, but omitted runtime `resolve`, a shared upstream `zone`, and a resolver. Naming services was better than hardcoding IPs, but did not make the original configuration automatically follow changed container addresses. This is a source finding; the audit does not invent an observed historical outage.

**Correction:** the final configuration adds `zone app_servers 64k`, `resolve` on both upstream entries, and `resolver 127.0.0.11 valid=2s ipv6=off`. Docker documents that address as its embedded DNS on custom networks. The pinned Nginx version supports upstream DNS re-resolution in the open-source edition, a capability available since 1.27.3. See [Docker DNS](https://docs.docker.com/engine/network/) and [Nginx upstream documentation](https://nginx.org/en/docs/http/ngx_http_upstream_module.html).

**Observed evidence:** the [changed-IP recovery check](evidence/runtime-report.json) replaced backend1, changing its address from **172.30.20.2 to 172.30.20.4** and its container ID. Ten subsequent responses split **5/5** between both backends, with Nginx's container unchanged. This exercises actual DNS recovery rather than a restart retaining the same IP.

## Finding 3 — Backend HTTP/1.0 prevented upstream connection reuse

**Before:** Nginx enabled an upstream keepalive pool, but the Python handler inherited `BaseHTTPRequestHandler`'s HTTP/1.0 default. Configuring reuse at the proxy alone did not establish persistent backend responses.

**Correction:** `Handler.protocol_version` is now `HTTP/1.1`, and responses include accurate `Content-Length`. A diagnostic `X-Backend-Connection` value remains constant for one accepted socket. The backend bounds concurrent connections and closes requests with unsupported methods safely. Nginx explicitly uses HTTP/1.1 and clears the upstream `Connection` header. [Python's HTTP server documentation](https://docs.python.org/3/library/http.server.html#http.server.BaseHTTPRequestHandler.protocol_version) explains the protocol and length requirements; [Nginx keepalive documentation](https://nginx.org/en/docs/http/ngx_http_upstream_module.html#keepalive) explains the proxy settings.

**Observed evidence:** the [baseline probe](evidence/baseline-network.json) recorded HTTP/1.0. The corrected [ten-request batch](evidence/runtime-report.json) recorded HTTP/1.1, one frontend TCP client port, and the same diagnostic socket ID across all five requests to each respective backend. Both client-to-proxy and proxy-to-backend reuse were observed.

## Final control and evidence map

| Control | Evidence to inspect |
| --- | --- |
| No backend host publishing; correct subnet membership | [Static results](evidence/static-results.xml) and [runtime inspection](evidence/runtime-report.json) |
| Stronger host/private boundary | [Baseline direct-IP HTTP 200](evidence/baseline-network.json) versus [final denied probes](evidence/runtime-report.json) |
| Service discovery after an IP change | [Old/new IPs and recovery](evidence/runtime-report.json), check `changed_ip_dns_recovery` |
| Round-robin, failover, and rejoin | [Runtime response records](evidence/runtime-report.json): 10 requests split 5/5; 25 failover requests, all HTTP 200 from backend2; restart restored 5/5 |
| Backend connection reuse | [Repeated socket IDs](evidence/runtime-report.json), check `frontend_and_upstream_keepalive` |
| Browser health | [Balanced](evidence/browser-balanced.json), [failover](evidence/browser-failover.json), and [recovered](evidence/browser-recovered.json) reports: zero unhandled exceptions or failed network requests |

## Scope and honest limits

Nginx OSS uses **passive** failure detection through failed requests and `max_fails`/`fail_timeout`; Compose health status does not automatically remove upstreams. `/healthz` checks gateway liveness, while `/readyz` checks whether a backend can answer. Retry success is limited to the measured GET workload: [Nginx cannot repair every failure after response bytes reach the client](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_next_upstream).

The local demo uses HTTP, not TLS. One load balancer and one Docker host remain single points of failure. Docker/root administrators are trusted and can reconfigure network access. A successful controlled zero-loss failover test is evidence for that experiment, not a guarantee of production availability.
