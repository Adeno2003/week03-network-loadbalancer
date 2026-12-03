# Week 5 — Reproduce the failover baseline

Record the normal response and then observe Nginx while Backend 1 is stopped. Run these commands from `week03-network-loadbalancer/` in Bash. This exercise briefly stops one backend in the local demo.

```bash
(
set -e
docker compose up --build --wait
trap 'docker compose start backend1' EXIT
curl -fsS http://localhost:8080/healthz
docker compose stop backend1
for attempt in {1..5}; do
  curl -fsS http://localhost:8080/healthz
  printf '\n'
done
docker compose logs --tail=20 nginx
)
```

Record the response before stopping Backend 1 and the five responses during the outage. Each outage response should report `status: ok` and `server: backend2`. Label the results with the commit you tested. The subshell's exit trap starts Backend 1 again even if the check fails. Run `docker compose down` when finished.

Related history: [Week 4 failure and recovery issue](https://github.com/Adeno2003/week03-network-loadbalancer/issues/4).
