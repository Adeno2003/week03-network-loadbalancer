# Week 7 – Backend network isolation

> **Submission scope** — Reference for the original load balancer. Count tasks and hours toward the project only if they were completed separately from the hands-on assignment. The separate project implementation is [PR #12](https://github.com/Adeno2003/week03-network-loadbalancer/pull/12) and its verification is [PR #13](https://github.com/Adeno2003/week03-network-loadbalancer/pull/13).

**Project** — Docker Network Load Balancer  
**Focus** — Backend network isolation  
**Total hours** — [Enter actual total. Course target is about 3 hours.]

## Goal

Verify that clients enter through Nginx and that neither Python backend publishes a host port.

## Test procedure

Compare `docker compose ps` and the effective Compose configuration. Check the published ports for Nginx, Backend 1, and Backend 2.

**Expected result** — Nginx publishes port 8080. Neither backend has a host port mapping.

**Recorded result** — CI passed the backend host-port isolation check. The Week 7 runbook explains how to verify the internal network configuration.

**Testing evidence** — [Week 7 runbook](https://github.com/Adeno2003/week03-network-loadbalancer/pull/10/files) · [CI isolation check](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/47058329720/job/144087247484)

## Task breakdown

- Check the Compose topology — [actual time]
- Document the port verification — [actual time]
- Peer PR reviews and branch testing — [actual time, if completed]

## Assigned issue update

- **Issue** — [#4 Backend Failure and Recovery Testing](https://github.com/Adeno2003/week03-network-loadbalancer/issues/4)
- **Progress summary** — The runbook documents how to verify the two backends join the internal network and only Nginx publishes a host port.
- **Key learning** — A service may be reachable by another container without having a published host port.
- **Additional information** — Issue #4 is open and assigned to Adeno2003. Its follow-up section links the Weeks 5–10 pull requests.

## Branch

- [week7-backend-isolation](https://github.com/Adeno2003/week03-network-loadbalancer/tree/week7-backend-isolation)

## Pull request update

- **Pull request** — [PR #10](https://github.com/Adeno2003/week03-network-loadbalancer/pull/10) (open)
- **Progress summary** — Adds commands to compare the effective Compose configuration and published port mappings.
- **Key learning** — Combine Compose configuration with actual container port output to verify isolation.
- **Additional information** — Integration CI verified that neither backend published a host port. The Week 7 PR documents the Compose topology check.
- **Project verification** — [Integration workflow results for PR #5](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/47058329720/job/144087247484)

## Wiki documentation check and update

The week’s changes document backend network isolation. The [project wiki Home page](https://github.com/Adeno2003/week03-network-loadbalancer/wiki) was created during catch-up and now links this week’s PR alongside the other testing runbooks.

## Peer pull request reviews

Two peer PR reviews and their branch test evidence are pending verification.

| Review | GitHub PR or review link | Findings and feedback | What I learned | Screenshot and recording |
| --- | --- | --- | --- | --- |
| 1 | [Add actual link] | [Record the branch, test, result, and feedback] | [Add takeaway] | [Attach evidence] |
| 2 | [Add actual link] | [Record the branch, test, result, and feedback] | [Add takeaway] | [Attach evidence] |
