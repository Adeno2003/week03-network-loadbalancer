# Week 3 – Load Balancer Testing

> **Submission scope** — Hands-on assignment evidence. Exclude this work and its reported hours from project totals. The separate project implementation is [PR #12](https://github.com/Adeno2003/week03-network-loadbalancer/pull/12) and its verification is [PR #13](https://github.com/Adeno2003/week03-network-loadbalancer/pull/13).

## Project
Docker Network Load Balancer

## Goal
This week, I tested my Nginx load balancer to see if it works correctly with two Python backend servers. I used GitHub Actions to run the tests without installing Docker on my computer.

## Test 1: Health Check
I tested whether the application was running correctly.

Command:
```bash
curl -i http://localhost:8080/healthz
```

Expected Result: HTTP 200 OK.

Actual Result: HTTP 200 OK.

Status: PASSED

## Test 2: Load Balancing
I sent 10 requests to the Nginx load balancer.

Expected Result: Both Python backend servers receive requests.

Actual Result:
- Backend 1 received 5 requests.
- Backend 2 received 5 requests.

Status: PASSED

## Test 3: Network Security
I checked whether the Python backend servers were directly exposed to the host.

Expected Result: Only Nginx publishes the application's host port.

Actual Result:
- Nginx publishes port 8080.
- Backend 1 has no published host port.
- Backend 2 has no published host port.
- Both backend servers were healthy.

Status: PASSED

## Test Results
- Health Check: PASSED
- Load Balancing: PASSED
- Network Security: PASSED

All three tests passed using GitHub Actions.

## Key Learnings
I learned how to test server health, load balancing, and network security. I also learned how to use GitHub Actions to run Docker tests automatically.

## Progress Summary
This week, I created a testing plan and tested my Nginx load balancer. All three tests passed. I confirmed that both Python backend servers received requests and that only Nginx published a host port.

## Next Steps
Test whether the service remains reachable when one backend stops, then verify that the backend returns to service. [Week 4 results](https://github.com/Adeno2003/week03-network-loadbalancer/blob/Bustervro-patch-1/week4-development-update.md)

## Testing Evidence
The [original Week 3 GitHub Actions run](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/42390943153) succeeded. The original report recorded five responses from each backend. The workflow requested ten responses and displayed the container port mappings. A [later integration run](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/47058329720/job/144087247484) independently asserted that both backends received traffic and neither published a host port.

## Week 3 development update

- **Total hours** — 4 hours
- **Task breakdown** — Testing documentation (1 hour), GitHub Actions (1 hour), results review and PR merge (1 hour), and peer PR review (1 hour), as reported in the Week 3 development update.
- **Branch and pull request** — [Testing branch](https://github.com/Adeno2003/week03-network-loadbalancer/tree/week3-testing) · [Merged PR #2](https://github.com/Adeno2003/week03-network-loadbalancer/pull/2)
- **Issue** — Add the original Week 3 issue link if available. [Issue #4](https://github.com/Adeno2003/week03-network-loadbalancer/issues/4) tracks the follow-up failover work.
- **Wiki** — [Project testing index](https://github.com/Adeno2003/week03-network-loadbalancer/wiki)
- **Evidence to add** — Test screenshots and the two peer PR review links with findings, screenshots, and recordings.
