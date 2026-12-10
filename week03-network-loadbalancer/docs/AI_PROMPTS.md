# AI disclosure and exact saved prompt appendix

**Current implementation tool:** ChatGPT, with separate implementation, frontend, and review agents. **Revision date:** December 9, 2026.

The user supplied the Week 03 networking assignment and asked for its completion. ChatGPT inspected the existing repository, revised the implementation, generated tests and documentation, and prepared the recording material. The student still needs to understand the delivered topology and record their own screen and webcam. No video recording or independent student authorship of these revisions is claimed.

## Historical prompt record and provenance

The repository already contained [ai-prompts.md](../audit/pre-revision/ai-prompts.md). Its original content is preserved below, including its attributed account of earlier prompts, Copilot use, and tests. Those statements are historical claims in that file; this revision does not independently verify the old conversations or adopt them as newly observed work. Current QA results come from the new test run and its evidence.

The preserved source is from [commit5e7493c](https://github.com/Adeno2003/week03-network-loadbalancer/tree/5e7493c077bb8fd37daec659ea37eb33f3103243/week03-network-loadbalancer). The intentionally insecure comparison at `audit/initial-compose.yml` was already labeled illustrative, so it is not being recast as an accidental flaw in the original working configuration.

`````markdown
# AI Use and Configuration Audit — Week 03

## Tool and actual prompts

**AI tool used:** ChatGPT (OpenAI). The full teacher assignment instructions were pasted into the chat before the short requests. The short, verbatim requests that directly led to the initial code files were:

1. `what i put on github for this assignment`
2. `what codes i put on github`

I subsequently asked ChatGPT for assistance uploading files, using Codespaces, testing, writing and updating the README and prompt log. I used GitHub Copilot in Codespaces for QA documentation; its changes were committed locally but a GitHub authentication failure prevented pushing that commit from Codespaces.

### Teacher-provided architecture prompt (included within the assignment; not a separate request)

> Act as a senior network systems architect. I need a multi-container network topology configured using Docker Compose (or Terraform/Cloud IaC) demonstrating isolated subnets and reverse-proxy load balancing for a web application.
>
> The architecture must include:
> 1. Two Isolated Network Subnets:
>    - `public_subnet`: Accessible from the host/internet.
>    - `private_subnet`: Isolated backend network with no direct external port exposure.
> 2. A Load Balancer (Nginx or HAProxy):
>    - Dual-homed on both `public_subnet` and `private_subnet`.
>    - Exposes port 80/443 to the host.
>    - Configured with an upstream pool distributing requests across backend instances using Round-Robin.
> 3. At least Two Web Application Backend Replicas (e.g., Node.js, Python, or Go):
>    - Connected ONLY to `private_subnet`.
>    - Each instance must return a unique identifier (e.g., container hostname or server ID) so I can verify which instance handled the request.
>    - Includes a simple health-check endpoint (`/healthz`).
>
> Provide the Docker Compose file, the load balancer configuration file (e.g., `nginx.conf`), the minimal backend application code, and step-by-step instructions to run and test it.

**Completeness note:** The entire longer teacher assignment message was also pasted into ChatGPT, but the text above is the teacher's embedded sample prompt, not that complete message. Copy the full first assignment message from the chat into an appendix if the instructor requires a verbatim log of *all* messages.

## Generated starter project and review

ChatGPT helped generate `docker-compose.yml`, `nginx.conf`, `app.py`, `Dockerfile`, docs, and a deliberately insecure comparison file `audit/initial-compose.yml`. The comparison file was intentionally designed for auditing **after** the starter was created; it was not a surprise mistake independently found in an older live deployment.

| Finding in the intentionally insecure comparison | Why wrong | Correction in running project |
|---|---|---|
| `3001:3000` and `3002:3000` host ports published | Direct backend access bypasses Nginx | No backend `ports` entries |
| Backends connected to `public_subnet` | Breaks intended two-tier boundary | Backend services on `private_subnet` only |
| Private subnet lacks `internal: true` | Weaker Docker network isolation | Marked internal |
| Bare backend addresses would be fragile if hard-coded | IP may change | Nginx uses service names, plus timeouts/retry rules |

The working topology exposes only Nginx host port 8080, and Nginx is connected to both networks.

## Actual tests performed and observed Nov 1 Pacific

- 10 requests: 5 served by `backend1`, 5 by `backend2`, each HTTP 200.
- Stopped `backend1`: observed requests returned HTTP 200 from `backend2`.
- Restarted `backend1`: both server IDs appeared again, with 10 HTTP 200 responses.
- Host `localhost:3000` returned connection refused.
- `/healthz` through Nginx returned HTTP 200.
- Browser app returned valid JSON; DevTools Console check remains incomplete. A favicon 404 appeared in logs.

## New revision and remaining testing

The revised code handles `/favicon.ico` with 204 rather than 404 and adds an optional GitHub Actions QA workflow so Docker tests can be repeated **without Codespaces**. Those modifications have not been demonstrated in the user's Codespace yet and must be tested before calling them passed.

**Limitations:** Docker bridge subnets are not cloud VPC subnets; this demo does not implement TLS, production HA, guaranteed zero-loss failover, or an always-on public URL. The real 5–7 minute webcam + screen recording is still required.
`````

## Current user requests

The user supplied the full Week 03 assignment brief, including the architecture prompt retained in the historical section above. The short requests in this conversation included these exact strings:

1. `do this assogment for me`
2. `do this assignment for mr` (appended to the Week 03 brief)
3. `do this assignment for me`

The assistant-to-agent instructions below were generated within ChatGPT to carry out that request; they are not represented as prompts independently typed by the student.

## Current revision: what changed

The [security audit](SECURITY_AUDIT.md) distinguishes three actual source omissions from demonstrated runtime results: the native-host reachability of an ordinary internal bridge, startup-only Nginx DNS resolution, and the backend HTTP/1.0 default despite proxy keepalive settings. The original working source was preserved before correction. No vulnerable source was deliberately manufactured for the new comparison.

## Exact saved agent task prompts

The following are literal assistant-to-agent instructions from the current implementation session. They are not presented as messages the student independently typed. File-ownership and coordination details are retained because they were part of the actual prompts.

### Infrastructure implementation

Source: [implementation-prompt.txt](implementation-prompt.txt).

`````text
Implement user's Week03 Docker network/load-balancer assignment by improving existing code in /workspace/scratch/afb7d1c25909/network-loadbalancer/week03-network-loadbalancer. Own docker-compose.yml, nginx.conf, app.py, Dockerfile, .dockerignore ONLY plus docs/implementation-prompt.txt exact this prompt. Existing draft preserved unchanged in audit/pre-revision/. Root handles QA/workflow/docs; another agent web/lab. Requirements: service names nginx/backend1/backend2, container backend port3000; onlynginx dual-homed public_subnet172.30.10.0/24 & private_subnet172.30.20.0/24. Private internal:true AND driver_opts com.docker.network.bridge.gateway_mode_ipv4:isolated (DockerEngine28+ confirmeddocs) to block native host direct privateIP. Nginx only publishedhost127.0.0.1:${LB_PORT:-8080}:80. Backendsprivateonly/noports, expose3000 okay, nonroot/read-only/no-new-privileges/dropALL where practical. Pin verified official image nginx:1.30.9-alpine and Python3.12.16-slim-bookworm (CI actualpull verifies). Nginx singleworker reproducibleRR with shared upstreamzone64k, resolver127.0.0.11 valid=2s ipv6off, each server backend1:3000/backend2:3000 resolve max_fails1 fail_timeout2s; roundrobin(default equal weights), keepalive16, HTTP1.1 Connection'', boundedconnect/read/sendtimeouts & safeGET proxy_next_upstream error timeout invalid_header http502/503/504, tries2, bufferbeforeclient. Dynamic DNS permits changed-IP recreation withoutLB restart. Nginx health GET/healthz local200 JSON {status:ok,component:nginx} (no upstream scheduling), GET/readyz proxy backend/healthz, GET/ and backend/healthz JSON with {status:ok,server:backend1|backend2,hostname:<actual>,path:<path>} plus backend response X-Backend-ID and X-Backend-Connection unique token per acceptedTCPconnection for measured upstream reuse. Backend uses stdlib HTTP/1.1 ThreadingHTTPServer correctContent-Length, safeGETs only, boundedhandlers/timeouts if easy; no packages. /favicon.ico204 local Nginx. Nginx /lab/ serves frontend static at /usr/share/nginx/html/lab/ via ./web mount; ensure /lab redirect /lab/; noautoAPIpoll. Header X-Load-Balancer nginx, Cache-Control no-store forproxiedJSON, CSP self forUI externalJS/CSS. Access log JSON or readable with request/status/upstreamaddr/upstreamstatus/connection/connection_requests, so retry attempts and downstreamreuse can be proved. Dockerhealthchecks backenddirectlocalhost3000/healthz,Nginxlocal/healthz; depends_on healthy. Keep deployment localHTTP noTLSclaim, oneLB singlepointoffailure acknowledgeddocs. Actual existing omissions: private internalbridge stillnativehostreachable, Nginxstartup-onlyDNS, backendHTTP1.0 preventsupstreamreuse. Improve those; do not manufactureflaws. SendAPI/header/configdetailsquickly. Docker unavailablelocally; root willrunrealtests viaGitHubActions. Ensure syntax compile/staticchecks possible; don'teditotherfiles.
`````

### Frontend implementation

Source: [frontend-prompt.txt](frontend-prompt.txt).

`````text
Build a polished plain HTML/CSS/JS networking demo dashboard for Week03 at /workspace/scratch/afb7d1c25909/network-loadbalancer/week03-network-loadbalancer/web/lab/ . Own only index.html app.js styles.css plus docs/frontend-prompt.txt exact this prompt. Nginx serves /lab/ static. GET / returns liveJSON {status:'ok',server:'backend1'|'backend2',hostname:<actual>,path:'/'} + X-Backend-ID, X-Backend-Connection, X-Load-Balancer headers. GET/healthz returnslocalgateway200 JSON {status:'ok',component:'nginx'}; /readyzproxiedbackendhealth200. UI no autoAPIrequests (important deterministicRRcounts), no externaldeps/assets/inlineJS/CSS strictCSPself. Design 'Network Lab' navy/teal/cream professionalresponsive with small accurate networktopology showing publicingress Nginx dual-homed privatebackend1/backend2; live responsepanel, two backend counters, sequentialrequestledger, actionbutton id=send-ten 'Send 10 Requests', id=send-one 'Send One Request', id=check-health 'Check Gateway Health'. Batch exactly10 sequential fetch('/') with cache:no-store; resetcounts andtable perbatch; display IDs/statuses/upstreamconnectiontoken but not call fakehealthstatus. summary#batch-summary text states total successes/failures +counts; tbody#request-rows table exact10 rows, each serverdataattr or [data-server]. #response-status,#response-body show actualdata. #backend1-count and#backend2-count numeric; #health-status initially'Not checked' then'200 OK' actual. #app-status accessiblemessage. Allpromiseerrors caught; intentionalfailuresdisplay, no promisesunhandled. Show instructions to stop/start backend1 interminal usingdockercompose commands (can'tstopfromweb), press10again showsurvivor thenrestart/retest. Don'tclaimuniversalzero-loss orTLS. Uselegendpublic/private and concise note backendportsnotpublished; usercanopenNetworkF12. UserstringstextContent; preventconcurrentclicks duringbatch. CSSmobile390pxnooverflow. Need page screenshotlooksfinished. Backendagent currentlyeditingmainconfig. RootownsQA anddocs. No otherfiles orGitHubwrites. Sendselectorandworkflowdetails afterwrite; don'tattemptlocalChromium unavailable.
`````

### Independent research, tests, and audit

Source: [review-prompt.txt](review-prompt.txt).

`````text
The following are exact assistant-to-review-agent task messages used for this build. They are not claimed to have been typed independently by the student.

Initial research task:
Research primary Docker/Nginx docs for user's Week03 hands-on topology assignment: dual-homed Nginx on public/private custom bridges,2 private backends, round-robin10requests, kill one retry without502, restart auto rejoins, health200, host backend ports denied. Need accurate isolation caveat: internal:true and no ports may still allow native Linux host to access containerIP. Investigate modern Docker gateway_mode_ipv4=isolated on internal bridge, supported versions and tests to prove host/public peer blocked. Also Nginx OSS dynamic Docker DNS resolve support currentversion (>=1.27.3), resolver127.0.0.11, upstreamzone, passive failures/ retry safeGET, one worker to prove even deterministic10, healthcheck not active load-balancer health integration. Find valid pinned image version suggestions using official sources only. Report URLs/refids and acceptance tests. No code/GitHubwrites yet. Existingrepo Adeno2003/week03-network-loadbalancer currently being inspected.

Implementation/review task:
Please now own tests/test_config.py (pytest static audit) and audit/baseline_check.py (Docker runtime initialhostreachability proof) under /workspace/scratch/afb7d1c25909/network-loadbalancer/week03-network-loadbalancer. Don'ttouchinfra/UI/rootQA. Initialrepo source preserved audit/pre-revision/{docker-compose.yml,nginx.conf,app.py,Dockerfile,README.md,etc}; sourcecommit5e7493c077bb8fd37daec659ea37eb33f3103243. Existing actual omissions: internal:true withoutisolated host bridge stilldirectreachable; NginxstartupDNS lacksresolve/sharedzone/resolver; backendHTTP1.0 despiteNGINXkeepalive. Newinfraagent addsisolatedgateway,Nginx1.30.9-alpine dynamicDockerDNS, backendHTTP1.1+X-Backend-Connection token. Static tests ~12meaningful checks configyaml parsePyYAML, no backendports/backendsprivate/nginxaloneboth, privateisolated CIDRs, loopback8080:80publishing, genuineNginxconfigdirectives/oneworker+timeouts+retryGETnotnon_idempotent; use stdlibAST/backendcodeimportcheckingHTTP1.1 notexpensivetestmirror. Baseline runtime script willrun GitHubCI beforefinalstack. Start baseline `docker compose -p week03baseline -f audit/pre-revision/docker-compose.yml up --build -d --wait`, inspectbackend1privateIP, direct nativehostHTTPrequest http://IP:3000 gets200 (actual observedgap; proxiesbypass). Also recordcurrentNGINXstartup-onlyresolver lack and backendprotocolHTTP/1.0 as sourcefinding notexecutedvulnerability claims. Save docs/evidence/baseline-network.json/.txt generated (rootwilldownloadartifact). Alwayscleanup EXACTbaselineprojectfinally; finalnewstacknotupyet. Need potentialold Dockerfile buildcontextrelativeauditfolder workscopiesexistingoldapp snapshot yes. baselineyamlIPbothsameCIDRsfinalsoalwaysdown first. Ifbaselinefails can'tfetch don'tfakereportfail appropriately. Baseline execution is audit demonstrateknownexistingbehavior intended200; script exit0whenobserved, no intentionalvulnerablewrite. Include exactreviewpromptlog docs/review-prompt.txt. Later create docs/SECURITY_AUDIT.md afterresults rootshares. Keeprootupdated fast.

Evidence-location follow-up:
Please put runtime baseline outputs in project/test-results/baseline-network.json and .txt (notdocs/evidence directly); workflow will uploadwhole test-results, root laterpersistsselectedartifact docs/evidence. Static pytestresults sameartifactfolder. Need baselineaudit runtimes expected directHTTP200; scriptrecord dockerengineversion. Write sourcefindings withoutclaim manual discovery. Root generating final qa_test.py orchestrating Compose+50requests duringkill+restart+changedIPrecreate+publicpeer/hostnegative+upstreamreuse. Shared projectroot preserved.
`````

### Docker runtime QA

Source: [runtime-prompt.txt](runtime-prompt.txt).

`````text
Please now OWN and REPLACE qa_test.py with robust stdlib Docker runtime QA; root's attempted write was aborted before dispatch so original qa_test.py should still exist. Required fresh workingdirROOT, configfromLB_PORT default8080, commandscoped dockercompose service IDs (nginx/backend1/backend2). Output test-results/runtime-report.json + runtime-evidence.txt with actualPASS/FAIL/checks/requests; nonzeroanyfailure; preserveeverymeasuredrequest (no clientlogicalrequestretry). Tests: Engine>=28, composeconfig/nginx-t; inspectexactmembershipnginxpublic+private, backendsonlyprivate/noPortBindings, loopback8080:80, privateinternalisolated; local/healthz200, /readyz200 realbackend;10sequentialrootGETs onONEhttp.clientHTTPConnection all2005+5alternating; assert1frontendTCPclientport &perbackend exactlyoneX-Backend-Connectiontoken repeated (realkeepaliveproof); stopbackend1,25requestsall200backend2zeroerrors, alwaysrestartfinally thenboundedhealthywait+bothIDsrecover10balanced w/unchangednginxcontainerID. Hostnegativeslocalhost3000/3001/3002 AND eachprivateIP:3000 socketconnecttimeout1.5 mustblocked. Public-only QApeer docker run -d --rm --networkpublic usingexistingbackendimageID overridecommand python -mhttp.server9000; uniqueqaUUIDname trackedcleanup; positivecontrolpeer->nginxpublicIP/healthz200; peer->eachprivateIP:3000blocked; privatebackends->peerPublicIP9000blocked withpositiveNginxwgetpeer9000 verifyinglisteneractuallyexists. DNSrecreationproof: capturebackend1oldIP,stop+rmexactservice, runprivate-onlyhelper image python sleep120 reservingoldIP via--ip, dockercomposeup-d--no-depsbackend1, waithealthy; assertnewIPdifferentandnewcontainerID, pollboth within20s,10balanced200 withoutnginxrestart;cleanupholderfinally andrestorebackend1ifneeded. Do testssequentially; cleanupownhelpersfinally, NEVERdownwholeproject inqa_test.py, CIworkflowhandlesdown. NohardcodedcontainerIPs otherthanobservedinspection/noexternalinternetprobes. Reporter count namedchecks accurate (around11). Need report warmupprobes distinct from measured25failoverrequests, no universalzerodowntimeclaim. Dockerunavailablelocalonlycompile. Otheragentsfree ifneedreviewask them. Keep clearPython~250-350lines. Senddonequick; rootwritingbrowser/workflow/docs. Log followupprompt docs/runtime-prompt.txt.
`````

## Verification disclosure

[GitHub Actions run 48474636445](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/48474636445) tested commit [`51532f9`](https://github.com/Adeno2003/week03-network-loadbalancer/commit/51532f91e67ecda86f8c31ad8a0e0412b0d84f1a) and completed successfully on December 9, 2026 Pacific. Saved evidence records [12 passing static tests](evidence/static-results.xml), [11 passing Docker runtime checks](evidence/runtime-report.json), and [2 passing Chromium tests](evidence/browser-results.xml). The [unchanged-source baseline](evidence/baseline-network.json) separately reproduced direct native-host HTTP 200 access to an unpublished backend under Docker Engine 29.4.2.

The corrected runtime evidence confirms the host and public-peer boundaries, a 5/5 split across ten sequential requests, 25 successful requests after stopping backend1, recovery after restart and a changed IP, and persistent connection reuse. Browser reports show no unhandled JavaScript exceptions or failed network requests in the measured flows. These are observed results from that run, not a universal availability guarantee. The historical prompt block above remains unchanged and may describe older incomplete checks; the current run supersedes those testing-status statements. The student still needs to record the required screen-and-webcam walkthrough and provide its video URL.
