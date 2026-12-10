# Week 9 – Backend return to rotation

> **Submission scope** — Reference for the original load balancer. Count tasks and hours toward the project only if they were completed separately from the hands-on assignment. The separate project implementation is [PR #12](https://github.com/Adeno2003/week03-network-loadbalancer/pull/12) and its verification is [PR #13](https://github.com/Adeno2003/week03-network-loadbalancer/pull/13).

**Project** — Docker Network Load Balancer  
**Focus** — Backend recovery and return to rotation  
**Total hours** — [Enter actual total. Course target is about 3 hours.]

## Goal

Verify that Backend 1 serves traffic again after recovery.

## Test procedure

Restart Backend 1 after stopping it in the failover exercise. Wait for its Compose health check, then make repeated requests to `/healthz` through Nginx.

**Expected result** — Backend 1 becomes healthy and appears again in a successful Nginx response.

**Recorded result** — CI passed the return-to-rotation check. The later architecture test also verified that Backend 1 could read a record updated during the outage.

**Testing evidence** — [Week 9 runbook](https://github.com/Adeno2003/week03-network-loadbalancer/pull/6/files) · [Recovery evidence](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/48452603951/job/148832364254)

## Task breakdown

- Document backend restart and wait — [actual time]
- Document the return-to-rotation check — [actual time]
- Peer PR reviews and branch testing — [actual time, if completed]

## Assigned issue update

- **Issue** — [#4 Backend Failure and Recovery Testing](https://github.com/Adeno2003/week03-network-loadbalancer/issues/4)
- **Progress summary** — The runbook documents how to restart Backend 1 and confirm through repeated `/healthz` requests that both backends are serving again.
- **Key learning** — Docker health and return to the Nginx rotation are separate checks. Nginx may briefly keep a backend out of rotation after it recovers.
- **Additional information** — Issue #4 is open and assigned to Adeno2003. Its follow-up section links the Weeks 5–10 pull requests.

## Branch

- [week9-backend-recovery](https://github.com/Adeno2003/week03-network-loadbalancer/tree/week9-backend-recovery)

## Pull request update

- **Pull request** — [PR #6](https://github.com/Adeno2003/week03-network-loadbalancer/pull/6) (open)
- **Progress summary** — Adds a bounded Compose health wait and a series of requests to observe both backend names.
- **Key learning** — The response body can show whether Backend 1 actually received traffic after restart.
- **Additional information** — Integration CI passed its check that Backend 1 returned to rotation. The Week 9 PR documents the manual recovery procedure.
- **Project verification** — [Integration workflow results for PR #5](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/47058329720/job/144087247484)

## Wiki documentation check and update

The week’s changes document backend recovery and return to rotation. The [project wiki Home page](https://github.com/Adeno2003/week03-network-loadbalancer/wiki) was created during catch-up and now links this week’s PR alongside the other testing runbooks.

## Peer pull request reviews

Two peer PR reviews and their branch test evidence are pending verification.

| Review | GitHub PR or review link | Findings and feedback | What I learned | Screenshot and recording |
| --- | --- | --- | --- | --- |
| 1 | [Add actual link] | [Record the branch, test, result, and feedback] | [Add takeaway] | [Attach evidence] |
| 2 | [Add actual link] | [Record the branch, test, result, and feedback] | [Add takeaway] | [Attach evidence] |
