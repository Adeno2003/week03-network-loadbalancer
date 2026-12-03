# Week 8 — Read Nginx retry logs

The local Nginx configuration retries eligible upstream connection errors, timeouts, and responses with status 502, 503, or 504. It allows two upstream attempts. Each access log entry records the final HTTP status and the upstream address or addresses involved.

During an isolated local failover exercise, use these commands from `week03-network-loadbalancer/`:

```bash
curl --fail-with-body --include --max-time 5 http://localhost:8080/healthz
docker compose logs --tail=30 nginx
```

Compare the final HTTP status, the `server` value in the body, and the log's upstream field. Multiple upstream addresses on a single request show that Nginx tried more than one backend. Later successful requests may list only the healthy backend while the failed backend is temporarily unavailable. Save the matching request and log line together.
