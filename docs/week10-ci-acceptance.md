# Week 10 — Acceptance criteria for integration CI

Compare the original [Week 3 workflow](../.github/workflows/week3-tests.yml) with the [integration workflow proposed in PR #5](https://github.com/Adeno2003/week03-network-loadbalancer/pull/5). The original branch workflow starts Compose, checks the health endpoint, and prints ten responses. The newer workflow asserts the following conditions:

| Check | Passing result |
| --- | --- |
| Health and distribution | Successful health responses identify both backends. |
| Port isolation | Docker inspection shows neither backend publishes a host port. |
| Failover | After Backend 1 stops, five requests are served by Backend 2. |
| Recovery | Backend 1 returns to the Nginx rotation within the retry loop. |
| Diagnostics | Container status and logs are printed before cleanup. |

Open the Actions run from the PR Checks tab. Confirm the workflow ran for the commit under review and record its link plus the first failed step, if any. A successful health-only run does not cover all five conditions.
