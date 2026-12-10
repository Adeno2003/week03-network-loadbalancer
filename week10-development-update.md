# Week 10 – Integration CI acceptance

> **Submission scope** — Reference for the original load balancer. Count tasks and hours toward the project only if they were completed separately from the hands-on assignment. The separate project implementation is [PR #12](https://github.com/Adeno2003/week03-network-loadbalancer/pull/12) and its verification is [PR #13](https://github.com/Adeno2003/week03-network-loadbalancer/pull/13).

**Project** — Docker Network Load Balancer  
**Focus** — Integration CI acceptance criteria  
**Total hours** — [Enter actual total. Course target is about 3 hours.]

## Goal

Define what CI needs to verify before accepting a load-balancer change.

## Test procedure

Open the Actions job for the PR and check startup, health and distribution, published port checks, failover, recovery, diagnostics, and cleanup.

**Expected result** — All checks pass. Logs are available to diagnose a failed step.

**Recorded result** — The integration job passed. The follow-up architecture job also passed authenticated record, owner isolation, and persisted state checks through Nginx and Compose.

**Testing evidence** — [Week 10 acceptance criteria](https://github.com/Adeno2003/week03-network-loadbalancer/pull/8/files) · [Baseline CI](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/47058329720/job/144087247484) · [Architecture CI](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/48452603951/job/148832364254)

## Task breakdown

- Define CI pass criteria — [actual time]
- Compare the criteria with the Actions job — [actual time]
- Peer PR reviews and branch testing — [actual time, if completed]

## Assigned issue update

- **Issue** — [#4 Backend Failure and Recovery Testing](https://github.com/Adeno2003/week03-network-loadbalancer/issues/4)
- **Progress summary** — The runbook defines pass criteria for health and distribution, backend port isolation, failover, recovery, and diagnostics.
- **Key learning** — An automated check needs a clear condition that fails when behavior changes.
- **Additional information** — Issue #4 is open and assigned to Adeno2003. Its follow-up section links the Weeks 5–10 pull requests.

## Branch

- [week10-ci-acceptance](https://github.com/Adeno2003/week03-network-loadbalancer/tree/week10-ci-acceptance)

## Pull request update

- **Pull request** — [PR #8](https://github.com/Adeno2003/week03-network-loadbalancer/pull/8) (open)
- **Progress summary** — Compares the original Week 3 workflow with the integration checks implemented in PR #5.
- **Key learning** — Match an Actions run to the commit being reviewed and use the first failed step to diagnose a problem.
- **Additional information** — PR #5 remains open. Its integration job passed all checks and cleaned up the test containers.
- **Project verification** — [Integration workflow results for PR #5](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/47058329720/job/144087247484)

## Wiki documentation check and update

The week’s changes document integration ci acceptance criteria. The [project wiki Home page](https://github.com/Adeno2003/week03-network-loadbalancer/wiki) was created during catch-up and now links this week’s PR alongside the other testing runbooks.

## Peer pull request reviews

Two peer PR reviews and their branch test evidence are pending verification.

| Review | GitHub PR or review link | Findings and feedback | What I learned | Screenshot and recording |
| --- | --- | --- | --- | --- |
| 1 | [Add actual link] | [Record the branch, test, result, and feedback] | [Add takeaway] | [Attach evidence] |
| 2 | [Add actual link] | [Record the branch, test, result, and feedback] | [Add takeaway] | [Attach evidence] |
