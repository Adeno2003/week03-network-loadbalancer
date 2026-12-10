# Week 6 – Health endpoint troubleshooting

> **Submission scope** — Reference for the original load balancer. Count tasks and hours toward the project only if they were completed separately from the hands-on assignment. The separate project implementation is [PR #12](https://github.com/Adeno2003/week03-network-loadbalancer/pull/12) and its verification is [PR #13](https://github.com/Adeno2003/week03-network-loadbalancer/pull/13).

**Project** — Docker Network Load Balancer  
**Focus** — Health endpoint and troubleshooting  
**Total hours** — [Enter actual total. Course target is about 3 hours.]

## Goal

Check what `/healthz` can tell me when a request succeeds or fails.

## Test procedure

Run `curl -i http://localhost:8080/healthz`. Compare its HTTP status, Nginx header, and JSON response. Use `docker compose ps` and `docker compose logs --tail=30 nginx backend1 backend2` to investigate a failure.

**Expected result** — HTTP 200, `X-Load-Balancer: nginx`, `status: ok`, and a backend name.

**Recorded result** — The CI health and distribution check passed. The Week 6 runbook lists the expected Nginx header and manual troubleshooting steps.

**Testing evidence** — [Week 6 runbook](https://github.com/Adeno2003/week03-network-loadbalancer/pull/11/files) · [CI health check](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/47058329720/job/144087247484)

## Task breakdown

- Document the health response — [actual time]
- Write troubleshooting steps — [actual time]
- Peer PR reviews and branch testing — [actual time, if completed]

## Assigned issue update

- **Issue** — [#4 Backend Failure and Recovery Testing](https://github.com/Adeno2003/week03-network-loadbalancer/issues/4)
- **Progress summary** — The runbook describes the expected `/healthz` response and shows how to inspect Compose status and logs if the endpoint fails.
- **Key learning** — The HTTP status, Nginx header, and JSON body each answer a different question about the request path.
- **Additional information** — Issue #4 is open and assigned to Adeno2003. Its follow-up section links the Weeks 5–10 pull requests.

## Branch

- [week6-health-endpoint](https://github.com/Adeno2003/week03-network-loadbalancer/tree/week6-health-endpoint)

## Pull request update

- **Pull request** — [PR #11](https://github.com/Adeno2003/week03-network-loadbalancer/pull/11) (open)
- **Progress summary** — Adds expected HTTP 200, `X-Load-Balancer: nginx`, backend identity, and troubleshooting commands.
- **Key learning** — A single healthy response confirms one request path. Checking both backend names takes multiple requests.
- **Additional information** — Integration CI passed the health and distribution check. The Week 6 PR documents additional manual checks.
- **Project verification** — [Integration workflow results for PR #5](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/47058329720/job/144087247484)

## Wiki documentation check and update

The week’s changes document health endpoint and troubleshooting. The [project wiki Home page](https://github.com/Adeno2003/week03-network-loadbalancer/wiki) was created during catch-up and now links this week’s PR alongside the other testing runbooks.

## Peer pull request reviews

Two peer PR reviews and their branch test evidence are pending verification.

| Review | GitHub PR or review link | Findings and feedback | What I learned | Screenshot and recording |
| --- | --- | --- | --- | --- |
| 1 | [Add actual link] | [Record the branch, test, result, and feedback] | [Add takeaway] | [Attach evidence] |
| 2 | [Add actual link] | [Record the branch, test, result, and feedback] | [Add takeaway] | [Attach evidence] |
