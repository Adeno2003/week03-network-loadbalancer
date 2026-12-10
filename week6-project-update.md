# Week 6 — Record ownership and isolation

**Project** — Authenticated Check Records on a Docker Load Balancer

## Goal

Keep each user's saved records separate even when they use the same check ID.

## Time and task breakdown

- Implement and verify owner-scoped records — [Enter actual project time.]
- Peer reviews and branch testing — [Enter actual project time.]
- **Total** — [Enter the actual total for the reporting week.]

## Assigned issue and progress

- **Issue** — [Project Issue #16](https://github.com/Adeno2003/week03-network-loadbalancer/issues/16)
- **Progress summary** — Use the owner and ID as the database key. Verify that Bob cannot read Alice's record and can create his own record with the same ID.
- **Result** — The ownership tests passed. Bob first received HTTP 404 and then retrieved his own note after saving it.
- **Key learning** — Scoping both database writes and reads to the authenticated owner enforces access at the point where records are stored.
- **Additional information** — The test exercises two distinct configured users.

## Branches and pull requests

[Implementation branch](https://github.com/Adeno2003/week03-network-loadbalancer/tree/architecture-persistent-checks) · [Verification branch](https://github.com/Adeno2003/week03-network-loadbalancer/tree/architecture-failover-verification)

[Owner-scoped queries](https://github.com/Adeno2003/week03-network-loadbalancer/blob/9f923b12a8273702382e986522eb8ede63dd6f87/week03-network-loadbalancer/checks.py) · [Passing run](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/48452603951/job/148832364254)

## Wiki check

[Project wiki](https://github.com/Adeno2003/week03-network-loadbalancer/wiki) · [Project architecture](https://github.com/Adeno2003/week03-network-loadbalancer/blob/5a1f5aaf390757d53dad5f48aa2fc6ecc92588c2/week03-network-loadbalancer/ARCHITECTURE.md)

## Peer pull request reviews

| Review | Link | Branch test result and feedback | What I learned | Screenshot and recording |
| --- | --- | --- | --- | --- |
| 1 | [Add actual review] | [Add result and feedback] | [Add takeaway] | [Attach evidence] |
| 2 | [Add actual review] | [Add result and feedback] | [Add takeaway] | [Attach evidence] |

This catch-up file groups work by milestone. Use the actual work dates when reporting weekly progress and exclude time or evidence already submitted for the hands-on assignment.
