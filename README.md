# Week 03 — Isolated Networks and Nginx Load Balancing

This hands-on assignment runs two private Python backends behind a dual-homed Nginx load balancer. It includes a browser dashboard, an AI configuration audit, automated Docker/network/browser tests, and recording/submission guides.

## Run the current project

Start Docker Desktop with Linux containers. Use Docker Engine **28 or later** and Docker Compose v2.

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
The revised configuration has passed 12 static checks. Docker and browser execution results are pending the first CI run of this revision.
<!-- QA_RESULTS_END -->

**Live Demo URL:** N/A - Local Docker Topology, as allowed by the assignment. Record your own screen and webcam together, then add the real video link to the submission template.

The earlier ZIP uploads and weekly notes remain in the repository. The links above identify the current Week 03 hands-on submission.
