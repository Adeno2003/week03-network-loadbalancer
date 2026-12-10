# Week 3 — JSON record API

**Project** — Authenticated Check Records on a Docker Load Balancer

## Goal

Store and retrieve a test note through a new API endpoint.

## Time and task breakdown

- Implement and verify record requests — [Enter actual project time.]
- Peer reviews and branch testing — [Enter actual project time.]
- **Total** — [Enter the actual total for the reporting week.]

## Assigned issue and progress

- **Issue** — [Project Issue #16](https://github.com/Adeno2003/week03-network-loadbalancer/issues/16)
- **Progress summary** — Implement PUT and GET for a check ID, verify the JSON body, and reject invalid notes.
- **Result** — The endpoint validates the ID, bounds the request size, and returns an error for an empty note. A valid note can be saved and fetched.
- **Key learning** — Request validation establishes a consistent API contract across both replicas.
- **Additional information** — The hands-on health endpoint remains background. This update covers the new record API only.

## Branches and pull requests

[Implementation branch](https://github.com/Adeno2003/week03-network-loadbalancer/tree/architecture-persistent-checks) · [Verification branch](https://github.com/Adeno2003/week03-network-loadbalancer/tree/architecture-failover-verification)

[API implementation](https://github.com/Adeno2003/week03-network-loadbalancer/blob/9f923b12a8273702382e986522eb8ede63dd6f87/week03-network-loadbalancer/checks.py) · [Test script](https://github.com/Adeno2003/week03-network-loadbalancer/blob/5a1f5aaf390757d53dad5f48aa2fc6ecc92588c2/week03-network-loadbalancer/verify_checks.py) · [Passing run](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/48452603951/job/148832364254)

## Wiki check

[Project wiki](https://github.com/Adeno2003/week03-network-loadbalancer/wiki) · [Project architecture](https://github.com/Adeno2003/week03-network-loadbalancer/blob/5a1f5aaf390757d53dad5f48aa2fc6ecc92588c2/week03-network-loadbalancer/ARCHITECTURE.md)

## Peer pull request reviews

| Review | Link | Branch test result and feedback | What I learned | Screenshot and recording |
| --- | --- | --- | --- | --- |
| 1 | [Add actual review] | [Add result and feedback] | [Add takeaway] | [Attach evidence] |
| 2 | [Add actual review] | [Add result and feedback] | [Add takeaway] | [Attach evidence] |

This catch-up file groups work by milestone. Use the actual work dates when reporting weekly progress and exclude time or evidence already submitted for the hands-on assignment.
