# Week 9 — Recovered replicas read current state

**Project** — Authenticated Check Records on a Docker Load Balancer

## Goal

Verify that a recovered backend serves the newest version of a saved record.

## Time and task breakdown

- Verify the updated record after recovery — [Enter actual project time.]
- Peer reviews and branch testing — [Enter actual project time.]
- **Total** — [Enter the actual total for the reporting week.]

## Assigned issue and progress

- **Issue** — [Project Issue #16](https://github.com/Adeno2003/week03-network-loadbalancer/issues/16)
- **Progress summary** — Restart Backend 1 after updating the note through Backend 2. Poll through Nginx until Backend 1 serves the updated value.
- **Result** — The recovery check passed. The restarted backend returned the value written during the outage.
- **Key learning** — A healthy container can accept requests again. Checking the updated value verifies that the recovered service sees current data.
- **Additional information** — The recovery test uses a bounded retry window.

## Branches and pull requests

[Implementation branch](https://github.com/Adeno2003/week03-network-loadbalancer/tree/architecture-persistent-checks) · [Verification branch](https://github.com/Adeno2003/week03-network-loadbalancer/tree/architecture-failover-verification)

[Recovery test](https://github.com/Adeno2003/week03-network-loadbalancer/blob/5a1f5aaf390757d53dad5f48aa2fc6ecc92588c2/week03-network-loadbalancer/verify_checks.py) · [Passing run](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/48452603951/job/148832364254)

## Wiki check

[Project wiki](https://github.com/Adeno2003/week03-network-loadbalancer/wiki) · [Project architecture](https://github.com/Adeno2003/week03-network-loadbalancer/blob/5a1f5aaf390757d53dad5f48aa2fc6ecc92588c2/week03-network-loadbalancer/ARCHITECTURE.md)

## Peer pull request reviews

| Review | Link | Branch test result and feedback | What I learned | Screenshot and recording |
| --- | --- | --- | --- | --- |
| 1 | [Add actual review] | [Add result and feedback] | [Add takeaway] | [Attach evidence] |
| 2 | [Add actual review] | [Add result and feedback] | [Add takeaway] | [Attach evidence] |

This catch-up file groups work by milestone. Use the actual work dates when reporting weekly progress and exclude time or evidence already submitted for the hands-on assignment.
