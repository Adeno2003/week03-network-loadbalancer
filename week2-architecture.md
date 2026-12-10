# Week 2 — Architecture Review

> **Submission scope** — Reference for the original load balancer. Count tasks and hours toward the project only if they were completed separately from the hands-on assignment. The separate project implementation is [PR #12](https://github.com/Adeno2003/week03-network-loadbalancer/pull/12) and its verification is [PR #13](https://github.com/Adeno2003/week03-network-loadbalancer/pull/13).

**Project:** Docker Network Load Balancer  
**Existing repository:** https://github.com/Adeno2003/week03-network-loadbalancer

## Goal

For Week 2, I am continuing my existing Docker network load balancer project. I am reviewing its architecture instead of creating a new application.

## Simple description

A browser or `curl` sends a request to Nginx. Nginx is the public entry point and passes requests to two Python backend servers. The backends are inside a private Docker network and do not publish ports directly to the host. The server that receives the request responds through Nginx.

## Architecture diagram

```mermaid
flowchart TD
    A[Browser or curl] -->|localhost:8080| B[Nginx load balancer]
    subgraph Public [Public Docker bridge network]
       B
    end
    subgraph Private [Internal Docker bridge network]
       C[Python backend 1 — port 3000]
       D[Python backend 2 — port 3000]
    end
    B --> C
    B --> D
```

## Architecture style and components

This is a **containerized, multi-tier reverse-proxy architecture**. Nginx handles incoming traffic, and two backend instances serve requests on an internal Docker network.

| Component | Job |
|---|---|
| Browser / curl | Sends HTTP requests |
| Nginx | Accepts public HTTP requests and routes them to available backends |
| Backend 1 and backend 2 | Return a simple HTTP/JSON response, including server identity |
| Public Docker network | Gives the Nginx container an entry network |
| Internal Docker network | Connects Nginx to backends without publishing backend host ports |

## Review findings and trade-offs

1. **Strength:** Only Nginx publishes a host port. The backend ports stay private to Docker.
2. **Strength:** Using two backends makes load distribution and basic failover possible.
3. **Limit:** The local demo does not by itself provide production TLS, cloud VPC security groups, or highly available Nginx.
4. **Limit:** In-memory work or data would not automatically be shared between the two backends. The current example is intentionally simple.
5. **Next improvement:** Run and record actual balancing, health-check, and failover results, then document what happened.

## How to check the architecture locally

> These commands require Docker Desktop / Docker Engine and Docker Compose. Run them in the folder containing `docker-compose.yml`.

```bash
docker compose up --build -d
docker compose ps
curl -i http://localhost:8080/healthz
```

Verify which services expose host ports using `docker compose ps`. If it matches the intended configuration, only Nginx publishes port 8080.

## Source verification

| Source | What the code confirms |
| --- | --- |
| [Docker Compose](https://github.com/Adeno2003/week03-network-loadbalancer/blob/week-2-architecture/week03-network-loadbalancer/docker-compose.yml) | Nginx maps host port 8080 to container port 80. Both Python services use the internal network without a published host port. |
| [Nginx configuration](https://github.com/Adeno2003/week03-network-loadbalancer/blob/week-2-architecture/week03-network-loadbalancer/nginx.conf) | Nginx sends requests to both upstreams on port 3000 using round-robin and can retry an eligible failed request. |
| [Python backend](https://github.com/Adeno2003/week03-network-loadbalancer/blob/week-2-architecture/week03-network-loadbalancer/app.py) | The health endpoint returns HTTP 200 and JSON with the backend identity. |

ChatGPT helped organize this review. The findings above come from inspecting the Week 2 source. Runtime verification is covered in [Week 3](https://github.com/Adeno2003/week03-network-loadbalancer/blob/week3-testing/week3-testing.md).

## Week 2 development update

- **Progress summary** — Reviewed the reverse proxy, container network configuration, and backend health endpoint.
- **Key learning** — Publishing a port exposes it to the host. A backend can listen on a port for other containers without publishing that port.
- **Branch and pull request** — [Architecture branch](https://github.com/Adeno2003/week03-network-loadbalancer/tree/week-2-architecture) · [Open PR #1](https://github.com/Adeno2003/week03-network-loadbalancer/pull/1)
- **Total hours and task breakdown** — [Enter actual time for source review, diagram, documentation, and peer review.]
- **Wiki** — [Project testing index](https://github.com/Adeno2003/week03-network-loadbalancer/wiki)
- **Evidence to add** — Architecture and Compose screenshots, any Week 2 issue link, and two peer review links with screenshots and recordings.
