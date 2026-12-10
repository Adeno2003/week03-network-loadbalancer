# Project submission

## Authenticated Check Records on a Docker Load Balancer

This project extends the existing Nginx and Docker Compose codebase with a small application for developers saving test notes. It adds a JSON API, bearer authentication, owner-scoped records, shared SQLite storage, and verification that saved records remain available across backend outages and container replacement.

[Implementation PR #12](https://github.com/Adeno2003/week03-network-loadbalancer/pull/12) · [Baseline architecture tests in PR #13](https://github.com/Adeno2003/week03-network-loadbalancer/pull/13) · [Architecture and run instructions](https://github.com/Adeno2003/week03-network-loadbalancer/blob/5a1f5aaf390757d53dad5f48aa2fc6ecc92588c2/week03-network-loadbalancer/ARCHITECTURE.md)

## Weekly updates

| Week | Project milestone |
| --- | --- |
| 2 | [Architecture and project scope](week2-project-update.md) |
| 3 | [JSON record API](week3-project-update.md) |
| 4 | [Shared storage across replicas](week4-project-update.md) |
| 5 | [Bearer authentication](week5-project-update.md) |
| 6 | [Record ownership and isolation](week6-project-update.md) |
| 7 | [Safe repeated writes](week7-project-update.md) |
| 8 | [Record updates during an outage](week8-project-update.md) |
| 9 | [Recovered replicas read current state](week9-project-update.md) |
| 10 | [CI and volume retention](week10-project-update.md) |

Each file is a separate development update. The milestone order organizes catch-up work. Enter actual dates, hours, assigned issues and peer review evidence before submission. Keep health, load distribution, and basic port checks from the original hands-on exercise out of the project totals. Review the Checks tab of the submission PR for the final container-replacement result.
