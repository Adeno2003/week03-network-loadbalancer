# Week 9 — Backend recovery verification

From `week03-network-loadbalancer/`, use this check after a local failover test in which Backend 1 was stopped. It starts the existing service and waits for its Docker health check.

```bash
set -e
docker compose up -d --no-deps --wait --wait-timeout 90 backend1
for attempt in {1..12}; do
  curl -fsS --max-time 5 http://localhost:8080/healthz
  printf '\n'
  sleep 1
done
```

Record at least one healthy response from each backend. If Backend 1 is healthy in Compose but never responds through Nginx, inspect the Nginx logs. The configuration uses a five-second passive failure window. If you recreated the backend and its address changed, restart Nginx in the local demo so it resolves the backend address again. Save your response output and the result of `docker compose ps`.
