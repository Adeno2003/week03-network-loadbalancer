# Week 6 — Health endpoint checks and failure diagnosis

From `week03-network-loadbalancer/`, start the demo with `docker compose up --build --wait`. Check Nginx and inspect the backend response.

```bash
curl --fail-with-body --include --max-time 5 http://localhost:8080/healthz
docker compose ps
```

Expect HTTP 200, the `X-Load-Balancer: nginx` header, and a JSON body with `status: ok`, `path: /healthz`, and `server` set to either backend. A single successful request verifies one request path. To diagnose a timeout or bad response, inspect `docker compose logs --tail=30 nginx backend1 backend2` and distinguish a listener problem from a backend problem.

Clean up with `docker compose down` when finished.
