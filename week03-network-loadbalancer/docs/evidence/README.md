# Saved execution evidence

These files were downloaded without editing from the **week03-qa-evidence** artifact of [GitHub Actions run #8](https://github.com/Adeno2003/week03-network-loadbalancer/actions/runs/48474636445). The run completed successfully on **December 9, 2026, at 8:49 p.m. Pacific** (December 10, 04:49 UTC).

**Tested code:** [`51532f91e67ecda86f8c31ad8a0e0412b0d84f1a`](https://github.com/Adeno2003/week03-network-loadbalancer/commit/51532f91e67ecda86f8c31ad8a0e0412b0d84f1a). **Environment:** native Linux Docker Engine **29.4.2**, Compose **5.1.3**, Python **3.12.16**, Chromium through Playwright. The final documentation/evidence commit does not change the tested application, QA scripts, or workflow.

| Evidence | What it establishes |
| --- | --- |
| [baseline-network.txt](baseline-network.txt) / [JSON](baseline-network.json) | The unchanged earlier configuration allowed a native-host HTTP 200 response from its private backend IP despite no published backend ports. The separate baseline project was removed afterward. |
| [runtime-evidence.txt](runtime-evidence.txt) / [runtime-report.json](runtime-report.json) | All 11 checks, 55 measured GETs, separate probes, actual port/network inspection, connection reuse, failover, recovery, private-IP denials, and a forced backend IP change. |
| [static-results.xml](static-results.xml) | 12 configuration checks passed. |
| [browser-results.xml](browser-results.xml) | 2 real Chromium tests passed. |
| [browser-balanced.png](browser-balanced.png) / [JSON](browser-balanced.json) | Desktop initial ten-request batch, 5/5 distribution. |
| [browser-failover.png](browser-failover.png) / [JSON](browser-failover.json) | Ten desktop requests succeed through backend2 with backend1 stopped. |
| [browser-recovered.png](browser-recovered.png) / [JSON](browser-recovered.json) | Recovered desktop batch is balanced; cumulative desktop record contains 30 backend GETs plus one gateway-health request. |
| [browser-mobile.png](browser-mobile.png) / [JSON](browser-mobile.json) | Separate ten-request mobile batch at 390px width. |
| [nginx-logs.txt](nginx-logs.txt) | Actual client/upstream status, routing, and connection records, including expected internal failures during fault injection. |
| [compose-status.txt](compose-status.txt) | Final three healthy services and the single published gateway port. |
| [manifest.json](manifest.json) | Source run, artifact identifiers, file sizes, and SHA-256 hashes for all 16 downloaded files. |

The desktop JSON snapshots are **cumulative**: do not add their arrays together as independent requests. The final desktop snapshot has 30 backend GETs; the mobile snapshot adds 10. Runtime batches independently contain 55 measured backend GETs. All 95 returned HTTP 200; recovery/readiness probes are separate.

These are measured outcomes for this controlled local lab. They do not establish universal zero-loss availability, TLS termination, or isolation against a trusted Docker/root administrator. The required student's own screen-and-webcam recording is not included in these screenshots.
