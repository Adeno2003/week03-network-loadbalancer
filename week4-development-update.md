# Week 4 – Backend failure and recovery

> **Submission scope** — Reference for the original load balancer. Count tasks and hours toward the project only if they were completed separately from the hands-on assignment. The separate project implementation is [PR #12](https://github.com/Adeno2003/week03-network-loadbalancer/pull/12) and its verification is [PR #13](https://github.com/Adeno2003/week03-network-loadbalancer/pull/13).

**Project** — Docker Network Load Balancer  
**Focus** — Backend failure and recovery  
**Total hours** — [Enter actual total. Course target is about 3 hours.]

## Goal

Check whether users can still reach the application if one backend stops.

## Test procedure

Start Compose from the application directory. Run `docker compose stop backend1`, call `curl -fsS http://localhost:8080/healthz`, then run `docker compose start backend1` and check `docker compose ps`.

**Expected result** — Nginx returns HTTP 200 from Backend 2 during the outage. Both backends become healthy after restart.

**Recorded result** — The original test report records both checks as passed.

**Testing evidence** — [Week 4 test results](https://github.com/Adeno2003/week03-network-loadbalancer/pull/3/files) · [Issue #4](https://github.com/Adeno2003/week03-network-loadbalancer/issues/4)

## Task breakdown

- Record the failure and recovery test — [actual time]
- Document the test results — [actual time]
- Peer PR reviews and branch testing — [actual time, if completed]

## Assigned issue update

- **Issue** — [#4 Backend Failure and Recovery Testing](https://github.com/Adeno2003/week03-network-loadbalancer/issues/4)
- **Progress summary** — Issue #4 and PR #3 record that Backend 2 continued serving requests with HTTP 200 after Backend 1 stopped. Both backends became healthy after Backend 1 restarted.
- **Key learning** — A successful response through Nginx during an outage shows that failover worked for that request. Checking both containers after restart verifies service health.
- **Additional information** — Issue #4 is open and assigned to Adeno2003. Its follow-up section links the Weeks 5–10 pull requests.

## Branch

- [Bustervro-patch-1](https://github.com/Adeno2003/week03-network-loadbalancer/tree/Bustervro-patch-1)

## Pull request update

- **Pull request** — [PR #3](https://github.com/Adeno2003/week03-network-loadbalancer/pull/3) (open)
- **Progress summary** — Adds the Week 4 results for startup, health, failover, and recovery.
- **Key learning** — Check the stopped service, the client response during the outage, and the service health after restart.
- **Additional information** — PR #3 records the manual results. The original screenshots were not available.
- **Project verification** — [Integration workflow results for PR #5](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/47058329720/job/144087247484)

## Wiki documentation check and update

The week’s changes document backend failure and recovery. The [project wiki Home page](https://github.com/Adeno2003/week03-network-loadbalancer/wiki) was created during catch-up and now links this week’s PR alongside the other testing runbooks.

## Peer pull request reviews

Two peer PR reviews and their branch test evidence are pending verification.

| Review | GitHub PR or review link | Findings and feedback | What I learned | Screenshot and recording |
| --- | --- | --- | --- | --- |
| 1 | [Add actual link] | [Record the branch, test, result, and feedback] | [Add takeaway] | [Attach evidence] |
| 2 | [Add actual link] | [Record the branch, test, result, and feedback] | [Add takeaway] | [Attach evidence] |
