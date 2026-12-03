# Week 7 — Verify backend network isolation

From `week03-network-loadbalancer/`, use `docker compose config` to inspect the declared topology, then start it with `docker compose up --build --wait`.

```bash
docker compose ps
docker compose port nginx 80
docker compose port backend1 3000
docker compose port backend2 3000
```

Only Nginx should report a host mapping, on port 8080. The two backend commands should report no published mapping and may exit nonzero. In the Compose configuration, both backends should join only `private_subnet`, which is marked `internal: true`. Nginx should join both networks.

Save both the effective configuration and the container port output as evidence. An unrelated listener on host port 3000 does not establish that either project backend publishes a port. Clean up with `docker compose down` when finished.
