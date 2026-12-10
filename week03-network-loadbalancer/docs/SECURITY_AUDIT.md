# Network configuration audit and corrections

**Review date:** December 9, 2026. **Scope:** the Week 03 local Docker Compose topology, Nginx routing, and Python backend protocol behavior.

ChatGPT reviewed the existing repository and preserved its working configuration from [commit `5e7493c`](https://github.com/Adeno2003/week03-network-loadbalancer/tree/5e7493c077bb8fd37daec659ea37eb33f3103243/week03-network-loadbalancer) in [audit/pre-revision](../audit/pre-revision). The corrections below address omissions in that actual source. They are not claimed to have been discovered or patched independently by the student.

**Runtime verification status: pending the GitHub Actions run.** The 12 static configuration checks passed locally. Docker is unavailable in the editing environment, so local inspection alone does not establish failover, traffic distribution, or host isolation. The baseline script and corrected-topology QA will produce the runtime evidence referenced below. Update this status from the actual result before submission.

## What the existing configuration already did correctly

The preserved Compose file published no backend ports, attached both backends only to the private bridge, and attached Nginx to both networks. Its upstream used service names, equal-weight round-robin, connection timeouts, and retry rules. These verified source properties were retained.

The older [audit/initial-compose.yml](../audit/initial-compose.yml) is explicitly labeled an **intentionally insecure comparison example**. Its published backend ports and flat networking were written for illustration after the earlier starter. They are not presented as surprise defects discovered in the actual pre-revision deployment. That comparison file is not used by the baseline runner or the final topology.

## Finding 1 — Internal networking did not exclude the native Docker host

**Before:** [the real earlier Compose file](../audit/pre-revision/docker-compose.yml) used `internal: true`, but no isolated gateway mode. An internal bridge ordinarily has a host-side address. Docker documents that the native Docker host can reach container IPs on such a network, even when no backend ports are published. A failed `localhost:3001` request alone therefore does not prove the stronger host boundary. [Docker network-create documentation](https://docs.docker.com/reference/cli/docker/network/create/) describes this distinction.

**Correction:** the final private bridge additionally sets `com.docker.network.bridge.gateway_mode_ipv4: isolated`. Docker Engine 28.0 introduced this mode for internal networks; it omits the usual host-side bridge address. Backends remain private-only and have no `ports` entries. The gateway publishes only `127.0.0.1:8080:80` by default, limiting the classroom service to the local machine. See [Docker port publishing](https://docs.docker.com/engine/network/port-publishing/) and [Engine 28 release notes](https://docs.docker.com/engine/release-notes/28/).

**Verification:** [baseline_check.py](../audit/baseline_check.py) runs the unchanged old topology, inspects its actual backend IP, and attempts a direct host HTTP request with proxy environment settings disabled. It expects the old backend's **200** response and records failures honestly. The corrected runtime QA then checks unpublished host ports, direct private-IP denial, and denial from a public-only peer, with a successful peer-to-Nginx request as a positive control. These runtime checks are pending until CI finishes.

## Finding 2 — Service names were resolved only during Nginx startup

**Before:** the old upstream named `backend1:3000` and `backend2:3000`, but omitted runtime `resolve`, a shared upstream `zone`, and a resolver. Naming services was better than hardcoding IPs, but did not make the original configuration automatically follow changed container addresses. This is a source finding; the audit does not invent an observed historical outage.

**Correction:** the final configuration adds `zone app_servers 64k`, `resolve` on both upstream entries, and `resolver 127.0.0.11 valid=2s ipv6=off`. Docker documents that address as its embedded DNS on custom networks. The pinned Nginx version supports upstream DNS re-resolution in the open-source edition, a capability available since 1.27.3. See [Docker DNS](https://docs.docker.com/engine/network/) and [Nginx upstream documentation](https://nginx.org/en/docs/http/ngx_http_upstream_module.html).

**Verification:** static tests check the actual directives. Runtime QA must replace a backend with a demonstrably different private IP and observe its return to traffic without restarting Nginx; a restart that happens to retain the same IP would not prove this correction.

## Finding 3 — Backend HTTP/1.0 prevented upstream connection reuse

**Before:** Nginx enabled an upstream keepalive pool, but the Python handler inherited `BaseHTTPRequestHandler`'s HTTP/1.0 default. Configuring reuse at the proxy alone did not establish persistent backend responses.

**Correction:** `Handler.protocol_version` is now `HTTP/1.1`, and responses include accurate `Content-Length`. A diagnostic `X-Backend-Connection` value remains constant for one accepted socket. The backend bounds concurrent connections and closes requests with unsupported methods safely. Nginx explicitly uses HTTP/1.1 and clears the upstream `Connection` header. [Python's HTTP server documentation](https://docs.python.org/3/library/http.server.html#http.server.BaseHTTPRequestHandler.protocol_version) explains the protocol and length requirements; [Nginx keepalive documentation](https://nginx.org/en/docs/http/ngx_http_upstream_module.html#keepalive) explains the proxy settings.

**Verification:** static tests check protocol declarations. The runtime check must see a repeated diagnostic connection value for multiple requests to each backend. This establishes actual reuse rather than inferring it from configuration.

## Final control and evidence map

| Control | Evidence to inspect |
| --- | --- |
| No backend host publishing; correct subnet membership | `tests/test_config.py`, Compose inspection in runtime QA |
| Stronger host/private boundary | Baseline direct-IP result versus final negative probes |
| Service discovery after an IP change | Recorded old/new backend IPs and successful recovery |
| Round-robin, failover, and rejoin | Actual response IDs, counts, status codes, and Nginx logs |
| Backend connection reuse | Repeated `X-Backend-Connection` IDs |
| Browser health | Saved HTTP statuses, screenshots, and unhandled-exception count |

## Scope and honest limits

Nginx OSS uses **passive** failure detection through failed requests and `max_fails`/`fail_timeout`; Compose health status does not automatically remove upstreams. `/healthz` checks gateway liveness, while `/readyz` checks whether a backend can answer. Retry success is limited to the measured GET workload: [Nginx cannot repair every failure after response bytes reach the client](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_next_upstream).

The local demo uses HTTP, not TLS. One load balancer and one Docker host remain single points of failure. Docker/root administrators are trusted and can reconfigure network access. A successful controlled zero-loss failover test is evidence for that experiment, not a guarantee of production availability.
