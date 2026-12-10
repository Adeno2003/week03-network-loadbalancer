# Week 5 – Repeatable failover test

> **Submission scope** — Reference for the original load balancer. Count tasks and hours toward the project only if they were completed separately from the hands-on assignment. The separate project implementation is [PR #12](https://github.com/Adeno2003/week03-network-loadbalancer/pull/12) and its verification is [PR #13](https://github.com/Adeno2003/week03-network-loadbalancer/pull/13).

**Project** — Docker Network Load Balancer  
**Focus** — Repeatable failover test  
**Total hours** — [Enter actual total. Course target is about 3 hours.]

## Goal

Make the outage test repeatable so another person can reproduce it.

## Test procedure

Save the first `/healthz` response, stop Backend 1, and make five requests through Nginx. Restore Backend 1 at the end of the test.

**Expected result** — All five outage requests succeed and identify Backend 2.

**Recorded result** — The integration job passed its five-request failover check. The weekly PR documents how to reproduce it.

**Testing evidence** — [Week 5 runbook](https://github.com/Adeno2003/week03-network-loadbalancer/pull/7/files) · [Integration run](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/47058329720/job/144087247484)

## Task breakdown

- Write the failover steps — [actual time]
- Document restoration and evidence — [actual time]
- Peer PR reviews and branch testing — [actual time, if completed]

## Assigned issue update

- **Issue** — [#4 Backend Failure and Recovery Testing](https://github.com/Adeno2003/week03-network-loadbalancer/issues/4)
- **Progress summary** — The runbook turns the Week 4 test into a repeatable sequence with a baseline response, five requests during an outage, and commands to restore Backend 1.
- **Key learning** — A baseline gives me something to compare with the outage responses. An exit trap restores Backend 1 even if the test ends early.
- **Additional information** — Issue #4 is open and assigned to Adeno2003. Its follow-up section links the Weeks 5–10 pull requests.

## Branch

- [week5-failover-baseline](https://github.com/Adeno2003/week03-network-loadbalancer/tree/week5-failover-baseline)

## Pull request update

- **Pull request** — [PR #7](https://github.com/Adeno2003/week03-network-loadbalancer/pull/7) (open)
- **Progress summary** — Adds a Bash procedure for starting Compose, stopping Backend 1, checking responses, and saving Nginx logs.
- **Key learning** — The backend name in the response shows which service handled the request.
- **Additional information** — Integration CI passed the five-request failover check. The Week 5 PR adds documentation.
- **Project verification** — [Integration workflow results for PR #5](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/47058329720/job/144087247484)

## Wiki documentation check and update

The week’s changes document repeatable failover test. The [project wiki Home page](https://github.com/Adeno2003/week03-network-loadbalancer/wiki) was created during catch-up and now links this week’s PR alongside the other testing runbooks.

## Peer pull request reviews

Two peer PR reviews and their branch test evidence are pending verification.

| Review | GitHub PR or review link | Findings and feedback | What I learned | Screenshot and recording |
| --- | --- | --- | --- | --- |
| 1 | [Add actual link] | [Record the branch, test, result, and feedback] | [Add takeaway] | [Attach evidence] |
| 2 | [Add actual link] | [Record the branch, test, result, and feedback] | [Add takeaway] | [Attach evidence] |
