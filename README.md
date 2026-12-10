# Week 03 — Isolated Networks and Nginx Load Balancing

This hands-on assignment runs two private Python backends behind a dual-homed Nginx load balancer. It includes a browser dashboard, an AI configuration audit, automated Docker/network/browser tests, and recording/submission guides.

## Run the current project

Start Docker Desktop with Linux containers. Use Docker Engine **28 or later** and Docker Compose v2 or later.

```bash
git clone https://github.com/Adeno2003/week03-network-loadbalancer.git network-lab
cd network-lab/week03-network-loadbalancer
docker compose up --build -d --wait
```

Open **http://127.0.0.1:8080/lab/** and click **Send 10 Requests**. The current application lives in the inner `week03-network-loadbalancer` folder.

## Assignment files

| Deliverable | Link |
| --- | --- |
| Setup, topology diagram, and explanation | [Project README](week03-network-loadbalancer/README.md) |
| Security and networking review | [Security audit](week03-network-loadbalancer/docs/SECURITY_AUDIT.md) |
| Exact AI prompt records | [AI prompts](week03-network-loadbalancer/docs/AI_PROMPTS.md) |
| Executed checks and evidence | [QA results](week03-network-loadbalancer/qa-results.md) |
| Simple 5–7 minute recording guide | [Video script](week03-network-loadbalancer/docs/VIDEO_SCRIPT.md) |
| Text to paste into the LMS | [Submission template](week03-network-loadbalancer/docs/SUBMISSION.md) |

The runtime suite checks round-robin distribution, 25 requests during a stopped-backend scenario, recovery, changed-IP DNS refresh, connection reuse, and actual host/public/private isolation. GitHub Actions also runs configuration checks and real Chromium tests.

<!-- QA_RESULTS_START -->
**Verified December 9, 2026:** [GitHub Actions run #8](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/48474636445) passed for [commit `51532f9`](https://github.com/Adeno2003/week03-network-loadbalancer/commit/51532f91e67ecda86f8c31ad8a0e0412b0d84f1a).

| Executed check | Observed result |
| --- | --- |
| Configuration / Docker runtime / Chromium suites | **12 / 11 / 2 passed** |
| Initial 10-request round-robin | **5 per backend**, alternating; all HTTP 200 |
| One backend stopped | **25 of 25 HTTP 200** from the remaining backend |
| Restart and changed-IP recovery | **5 per backend** in each new 10-request batch; Nginx stayed running |
| Host and cross-subnet boundaries | Direct backend access blocked; gateway positive controls passed |
| Desktop and mobile browser | **40 backend GETs HTTP 200**, no unhandled JavaScript errors or failed network requests |

Read the [completed QA checklist](week03-network-loadbalancer/qa-results.md) and [saved reports/screenshots](week03-network-loadbalancer/docs/evidence/README.md). The unchanged earlier topology also reproduced a real native-host isolation gap before the corrected configuration passed its negative tests.
<!-- QA_RESULTS_END -->

**Live Demo URL:** N/A - Local Docker Topology, as allowed by the assignment. Record your own screen and webcam together, then add the real video link to the submission template.

The earlier ZIP uploads and weekly notes remain in the repository. The links above identify the current Week 03 hands-on submission.
