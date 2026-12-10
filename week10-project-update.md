# Week 10 — CI and volume retention

**Project** — Authenticated Check Records on a Docker Load Balancer

## Goal

Make the project acceptance tests repeatable and check whether data survives container replacement.

## Time and task breakdown

- Automate integration and volume-retention checks — [Enter actual project time.]
- Peer reviews and branch testing — [Enter actual project time.]
- **Total** — [Enter the actual total for the reporting week.]

## Assigned issue and progress

- **Issue** — [Project Issue #16](https://github.com/Adeno2003/week03-network-loadbalancer/issues/16)
- **Progress summary** — Run the API tests locally and through Nginx in GitHub Actions. Save a record, recreate the Compose containers with the named volume intact, and read the record through Nginx.
- **Result** — The original architecture CI run passed. The new volume-retention check has its own result in this PR's Checks tab.
- **Key learning** — Container replacement tests storage persistence across a stronger lifecycle change than restarting one replica.
- **Additional information** — The final CI cleanup removes the temporary test volume after verification.

## Branches and pull requests

[Implementation branch](https://github.com/Adeno2003/week03-network-loadbalancer/tree/architecture-persistent-checks) · [Verification branch](https://github.com/Adeno2003/week03-network-loadbalancer/tree/architecture-failover-verification)

[Original architecture CI](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/48452603951/job/148832364254) · [Architecture verification PR](https://github.com/Adeno2003/week03-network-loadbalancer/pull/13)

## Wiki check

[Project wiki](https://github.com/Adeno2003/week03-network-loadbalancer/wiki) · [Project architecture](https://github.com/Adeno2003/week03-network-loadbalancer/blob/5a1f5aaf390757d53dad5f48aa2fc6ecc92588c2/week03-network-loadbalancer/ARCHITECTURE.md)

## Peer pull request reviews

| Review | Link | Branch test result and feedback | What I learned | Screenshot and recording |
| --- | --- | --- | --- | --- |
| 1 | [Add actual review] | [Add result and feedback] | [Add takeaway] | [Attach evidence] |
| 2 | [Add actual review] | [Add result and feedback] | [Add takeaway] | [Attach evidence] |

This catch-up file groups work by milestone. Use the actual work dates when reporting weekly progress and exclude time or evidence already submitted for the hands-on assignment.
