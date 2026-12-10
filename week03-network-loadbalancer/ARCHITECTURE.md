# Docker Network Load Balancer

The Week 3 lab verified health, routing, and network isolation. The architecture extension lets two private Python backends store authenticated test notes through one Nginx endpoint. Its target users are developers recording the outcome of load-balancer exercises.

## Design

Nginx publishes port 8080. Both Python services listen only on the internal Docker network. They share a named volume mounted at /data on a single Docker host. SQLite transactions serialize writes, and an owner plus check ID identifies a record. The API derives the owner from the bearer token and scopes every record query to that owner. A PUT repeats safely for the same owner, ID, and note. Health checks verify process liveness independently of storage.

Shared SQLite keeps this exercise self-contained. It assumes a local Docker volume that supports SQLite locks. A host or volume failure can take down both replicas or their data. For a multi-host deployment use a network database such as PostgreSQL, terminate HTTPS, and replace the two configured demo credentials with managed user authentication. Run the demonstration on a trusted local machine.

## Run and verify

From the repository's week03-network-loadbalancer directory, generate two random credentials and start Compose.

```bash
export CHECKS_TOKEN_ALICE="$(python3 -c 'import secrets; print(secrets.token_hex(24))')"
export CHECKS_TOKEN_BOB="$(python3 -c 'import secrets; print(secrets.token_hex(24))')"
docker compose up --build --wait --wait-timeout 90
python3 verify_checks.py --compose-url http://127.0.0.1:8080
```

The check script records a note, verifies owner isolation, stops backend1, updates the record through backend2, and restarts backend1. It confirms that backend1 serves the update after recovering. Run `python3 verify_checks.py` for an HTTP test with two locally spawned backend processes. `docker compose down` stops Compose and preserves the named volume.

## Weekly development evidence

| Week | Work | Existing GitHub evidence |
| --- | --- | --- |
| 4 | Verify outage and recovery | [PR #3](https://github.com/Adeno2003/week03-network-loadbalancer/pull/3) |
| 5 | Document a repeatable failover test | [PR #7](https://github.com/Adeno2003/week03-network-loadbalancer/pull/7) |
| 6 | Document health checks and diagnosis | [PR #11](https://github.com/Adeno2003/week03-network-loadbalancer/pull/11) |
| 7 | Verify backend isolation | [PR #10](https://github.com/Adeno2003/week03-network-loadbalancer/pull/10) |
| 8 | Read Nginx retry logs | [PR #9](https://github.com/Adeno2003/week03-network-loadbalancer/pull/9) |
| 9 | Verify return to rotation | [PR #6](https://github.com/Adeno2003/week03-network-loadbalancer/pull/6) |
| 10 | Define integration acceptance checks | [PR #8](https://github.com/Adeno2003/week03-network-loadbalancer/pull/8) |

The architecture extension adds follow-up implementation and tests. The weekly PRs retain the evidence for each earlier milestone.
