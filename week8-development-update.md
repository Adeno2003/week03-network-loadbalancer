# Week 8 – Nginx retry logs

> **Submission scope** — Reference for the original load balancer. Count tasks and hours toward the project only if they were completed separately from the hands-on assignment. The separate project implementation is [PR #12](https://github.com/Adeno2003/week03-network-loadbalancer/pull/12) and its verification is [PR #13](https://github.com/Adeno2003/week03-network-loadbalancer/pull/13).

**Project** — Docker Network Load Balancer  
**Focus** — Nginx retry logs  
**Total hours** — [Enter actual total. Course target is about 3 hours.]

## Goal

Use Nginx logs to see what happened to a request during an outage.

## Test procedure

During a local test with one backend stopped, call `/healthz` and run `docker compose logs --tail=30 nginx`. Match the response to its access log entry.

**Expected result** — If Nginx retries a request, the matching entry can show more than one upstream address and the final HTTP status.

**Recorded result** — CI confirmed failover and collected logs. The individual retry log entry still needs to be captured for this exercise.

**Testing evidence** — [Week 8 runbook](https://github.com/Adeno2003/week03-network-loadbalancer/pull/9/files) · [CI log collection](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/47058329720/job/144087247484)

## Task breakdown

- Document the retry conditions — [actual time]
- Write the log capture steps — [actual time]
- Peer PR reviews and branch testing — [actual time, if completed]

## Assigned issue update

- **Issue** — [#4 Backend Failure and Recovery Testing](https://github.com/Adeno2003/week03-network-loadbalancer/issues/4)
- **Progress summary** — The runbook explains how to match a client response with its Nginx access log to see whether Nginx tried more than one upstream.
- **Key learning** — A successful final status can follow an earlier failed upstream attempt. The upstream address field helps show what happened.
- **Additional information** — Issue #4 is open and assigned to Adeno2003. Its follow-up section links the Weeks 5–10 pull requests.

## Branch

- [week8-nginx-retry-logs](https://github.com/Adeno2003/week03-network-loadbalancer/tree/week8-nginx-retry-logs)

## Pull request update

- **Pull request** — [PR #9](https://github.com/Adeno2003/week03-network-loadbalancer/pull/9) (open)
- **Progress summary** — Documents the local retry conditions, the two-attempt limit, and the logs to capture during failover.
- **Key learning** — Save the matching response and access log line together so a reviewer can trace the request.
- **Additional information** — Integration CI successfully collected logs. A matching retry log line for the Week 8 exercise still needs evidence.
- **Project verification** — [Integration workflow results for PR #5](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/47058329720/job/144087247484)

## Wiki documentation check and update

The week’s changes document nginx retry logs. The [project wiki Home page](https://github.com/Adeno2003/week03-network-loadbalancer/wiki) was created during catch-up and now links this week’s PR alongside the other testing runbooks.

## Peer pull request reviews

Two peer PR reviews and their branch test evidence are pending verification.

| Review | GitHub PR or review link | Findings and feedback | What I learned | Screenshot and recording |
| --- | --- | --- | --- | --- |
| 1 | [Add actual link] | [Record the branch, test, result, and feedback] | [Add takeaway] | [Attach evidence] |
| 2 | [Add actual link] | [Record the branch, test, result, and feedback] | [Add takeaway] | [Attach evidence] |
