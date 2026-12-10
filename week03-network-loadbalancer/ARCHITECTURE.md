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

## Project scope and evidence

The hands-on assignment established the Nginx baseline, including health checks, request distribution, and network isolation. The weekly files from the original load balancer remain available as background. Exclude any exercise, documentation, test evidence, and hours already used for the hands-on assignment from the project submission.

| Project work beyond the lab | Evidence |
| --- | --- |
| Implement a JSON API for saving and retrieving check notes | [Implementation PR #12](https://github.com/Adeno2003/week03-network-loadbalancer/pull/12) |
| Authenticate callers and scope records to their owner | [Implementation PR #12](https://github.com/Adeno2003/week03-network-loadbalancer/pull/12) |
| Share persistent state across two backend replicas using SQLite on a named volume | [Implementation PR #12](https://github.com/Adeno2003/week03-network-loadbalancer/pull/12) |
| Confirm that Backend 2 can update a saved record during the outage and Backend 1 can read that update after recovery | [Verification PR #13](https://github.com/Adeno2003/week03-network-loadbalancer/pull/13) · [Passing Actions run](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/48452603951/job/148832364254) |

Report these changes on the dates the work took place. Use the original weekly files to explain what the project builds on. A weekly project update still needs its own distinct contribution, actual hours, and the required peer-review evidence.
