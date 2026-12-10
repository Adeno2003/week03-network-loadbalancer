# Week 5 — Bearer authentication

**Project** — Authenticated Check Records on a Docker Load Balancer

## Goal

Require a valid configured credential before accessing records.

## Time and task breakdown

- Implement and test authentication — [Enter actual project time.]
- Peer reviews and branch testing — [Enter actual project time.]
- **Total** — [Enter the actual total for the reporting week.]

## Assigned issue and progress

- **Issue** — [Project Issue #16](https://github.com/Adeno2003/week03-network-loadbalancer/issues/16)
- **Progress summary** — Read the bearer credential, match it to a configured owner, and check missing and invalid credentials.
- **Result** — The test received HTTP 401 for requests with missing or invalid credentials.
- **Key learning** — Authentication derives the record owner from the verified credential. The request body only contains the note.
- **Additional information** — The two credentials are intended for the local course demo. CI generates disposable credentials.

## Branches and pull requests

[Implementation branch](https://github.com/Adeno2003/week03-network-loadbalancer/tree/architecture-persistent-checks) · [Verification branch](https://github.com/Adeno2003/week03-network-loadbalancer/tree/architecture-failover-verification)

[Authentication implementation](https://github.com/Adeno2003/week03-network-loadbalancer/blob/9f923b12a8273702382e986522eb8ede63dd6f87/week03-network-loadbalancer/checks.py) · [Passing run](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/48452603951/job/148832364254)

## Wiki check

[Project wiki](https://github.com/Adeno2003/week03-network-loadbalancer/wiki) · [Project architecture](https://github.com/Adeno2003/week03-network-loadbalancer/blob/5a1f5aaf390757d53dad5f48aa2fc6ecc92588c2/week03-network-loadbalancer/ARCHITECTURE.md)

## Peer pull request reviews

| Review | Link | Branch test result and feedback | What I learned | Screenshot and recording |
| --- | --- | --- | --- | --- |
| 1 | [Add actual review] | [Add result and feedback] | [Add takeaway] | [Attach evidence] |
| 2 | [Add actual review] | [Add result and feedback] | [Add takeaway] | [Attach evidence] |

This catch-up file groups work by milestone. Use the actual work dates when reporting weekly progress and exclude time or evidence already submitted for the hands-on assignment.
