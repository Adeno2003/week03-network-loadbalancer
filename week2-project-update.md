# Week 2 — Architecture and project scope

**Project** — Authenticated Check Records on a Docker Load Balancer

## Goal

Define a project that lets developers save load-balancer test notes and read them from either replica.

## Time and task breakdown

- Review the architecture and trade-offs — [Enter actual project time.]
- Peer reviews and branch testing — [Enter actual project time.]
- **Total** — [Enter the actual total for the reporting week.]

## Assigned issue and progress

- **Issue** — [Project Issue #16](https://github.com/Adeno2003/week03-network-loadbalancer/issues/16)
- **Progress summary** — Decide where to store shared records, how requests reach the replicas, and how the system identifies the record owner.
- **Result** — Nginx routes to two private Python replicas. Both mount a single-host volume for SQLite. The browser or CLI client sends credentials with each API request.
- **Key learning** — The shared volume preserves records across replica replacement on one Docker host. A second host would need a storage design that works across hosts.
- **Additional information** — Owner-scoped records and shared storage are new project requirements.

## Branches and pull requests

[Implementation branch](https://github.com/Adeno2003/week03-network-loadbalancer/tree/architecture-persistent-checks) · [Verification branch](https://github.com/Adeno2003/week03-network-loadbalancer/tree/architecture-failover-verification)

[Architecture design](https://github.com/Adeno2003/week03-network-loadbalancer/blob/5a1f5aaf390757d53dad5f48aa2fc6ecc92588c2/week03-network-loadbalancer/ARCHITECTURE.md) · [PR #12](https://github.com/Adeno2003/week03-network-loadbalancer/pull/12)

## Wiki check

[Project wiki](https://github.com/Adeno2003/week03-network-loadbalancer/wiki) · [Project architecture](https://github.com/Adeno2003/week03-network-loadbalancer/blob/5a1f5aaf390757d53dad5f48aa2fc6ecc92588c2/week03-network-loadbalancer/ARCHITECTURE.md)

## Peer pull request reviews

| Review | Link | Branch test result and feedback | What I learned | Screenshot and recording |
| --- | --- | --- | --- | --- |
| 1 | [Add actual review] | [Add result and feedback] | [Add takeaway] | [Attach evidence] |
| 2 | [Add actual review] | [Add result and feedback] | [Add takeaway] | [Attach evidence] |

This catch-up file groups work by milestone. Use the actual work dates when reporting weekly progress and exclude time or evidence already submitted for the hands-on assignment.
