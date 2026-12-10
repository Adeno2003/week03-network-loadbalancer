# Week 4 — Shared storage across replicas

**Project** — Authenticated Check Records on a Docker Load Balancer

## Goal

Make a record written by one replica available through the other.

## Time and task breakdown

- Wire storage and verify cross-replica reads — [Enter actual project time.]
- Peer reviews and branch testing — [Enter actual project time.]
- **Total** — [Enter the actual total for the reporting week.]

## Assigned issue and progress

- **Issue** — [Project Issue #16](https://github.com/Adeno2003/week03-network-loadbalancer/issues/16)
- **Progress summary** — Add a shared Docker volume and store records in SQLite. Write through one process and read the same record through the other.
- **Result** — The two-process check passed with a shared database file. The Compose configuration mounts the same named volume in both replicas.
- **Key learning** — A database shared by both backends makes application state independent of which replica serves the request.
- **Additional information** — The extended suite also tests database retention when all Compose containers are replaced.

## Branches and pull requests

[Implementation branch](https://github.com/Adeno2003/week03-network-loadbalancer/tree/architecture-persistent-checks) · [Verification branch](https://github.com/Adeno2003/week03-network-loadbalancer/tree/architecture-failover-verification)

[Volume configuration](https://github.com/Adeno2003/week03-network-loadbalancer/blob/9f923b12a8273702382e986522eb8ede63dd6f87/week03-network-loadbalancer/docker-compose.yml) · [Passing run](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/48452603951/job/148832364254)

## Wiki check

[Project wiki](https://github.com/Adeno2003/week03-network-loadbalancer/wiki) · [Project architecture](https://github.com/Adeno2003/week03-network-loadbalancer/blob/5a1f5aaf390757d53dad5f48aa2fc6ecc92588c2/week03-network-loadbalancer/ARCHITECTURE.md)

## Peer pull request reviews

| Review | Link | Branch test result and feedback | What I learned | Screenshot and recording |
| --- | --- | --- | --- | --- |
| 1 | [Add actual review] | [Add result and feedback] | [Add takeaway] | [Attach evidence] |
| 2 | [Add actual review] | [Add result and feedback] | [Add takeaway] | [Attach evidence] |

This catch-up file groups work by milestone. Use the actual work dates when reporting weekly progress and exclude time or evidence already submitted for the hands-on assignment.
