# Week 03 video script — Network isolation and load balancing

**Target length:** about 6 minutes 30 seconds, including clicks and terminal commands. Use simple, steady speech and pause while the screen changes. Your **screen and webcam/face must be visible together** throughout the recording.

This is a recording guide, not evidence that a video has already been made. Show the actual results on your computer and describe what you observe. The AI-assisted review and code changes are disclosed honestly below.

## Set up before recording

1. Start Docker Desktop with **Linux containers**. This project requires **Docker Engine 28 or later** for the private bridge's isolated gateway mode. Check the **Server** version with `docker version`.
2. Open a terminal at the repository root, then enter the application folder:

   ```powershell
   cd week03-network-loadbalancer
   ```

   The repository contains an application folder with the same name. Run all Docker Compose commands from that inner folder, where `docker-compose.yml` is located.

3. Build and start the environment before your rehearsal so image downloads do not use recording time:

   ```powershell
   docker compose up --build -d --wait
   docker compose ps
   ```

4. Open **http://127.0.0.1:8080/lab/**. Keep a PowerShell terminal beside the browser. On Windows, use **`curl.exe`** in the commands below; this avoids PowerShell's older `curl` alias.
5. Open the [README](../README.md), [original Compose snapshot](../audit/pre-revision/docker-compose.yml), current `docker-compose.yml`, and current `nginx.conf` in your editor. Find `internal: true`, `gateway_mode_ipv4: isolated`, and the upstream `resolve` settings.
6. Open browser DevTools with **F12**. In **Network**, enable **Preserve log**. Keep **Console** available too.
7. Test your microphone, webcam overlay, and screen capture. Rehearse the commands once. Before the final recording, make sure both backends are running and healthy. Avoid a second tab that sends test requests while you measure the ten-request distribution.

---

## 0:00–1:30 — Topology diagram and AI configuration audit

**Show:** the README topology diagram, the original Compose snapshot, and the corrected configuration. Point to the two networks, Nginx's two network connections, and the backend services' private-only connections.

### Say

Hi, my name is Aden. This is my Week Three network isolation and load balancing project. It uses Docker Compose, Nginx, and two small Python applications.

The public network receives traffic at the gateway. Nginx connects to both networks, but the two backends connect only to the private network. Only Nginx publishes a port on my computer. The backend ports are not published.

I used ChatGPT to help with the configuration and review. The AI-assisted review found that marking a bridge internal was not enough to block every direct connection from a native Docker host. The updated setup adds isolated gateway mode to strengthen that boundary.

This saved file is the actual earlier configuration. Another improvement lets Nginx refresh Docker service names when a backend's address changes. These changes show why generated network settings need verification.

## 1:30–3:15 — Launch and live traffic distribution

**Do, in order:**

1. Run `docker compose up --build -d --wait`, then `docker compose ps`. Show Nginx and both backends running.
2. Open the dashboard at `http://127.0.0.1:8080/lab/`.
3. Click **Send 10 Requests** once.
4. Show both counters and the ten rows in the request ledger. Point to the backend IDs, HTTP statuses, and hostnames.
5. Inspect one request to `/` in DevTools Network. Show **200**, `X-Load-Balancer`, `X-Backend-ID`, and `X-Backend-Connection`.

### Say

I am starting the environment with Docker Compose. The container list shows the gateway and both application instances. The gateway is available on port eighty eighty.

Now I will send ten requests. This button makes ten real requests, one at a time. It does not make background requests on its own.

The results show which backend handled each request. With both instances available, the batch is split evenly: five requests to backend one and five to backend two. The server IDs alternate, and every response in this batch is HTTP two hundred.

This is round-robin balancing. Nginx shares the work between the two equally configured backends. The applications return their own identities, so I can verify the distribution from real responses.

In the Network tab, I can also see the gateway and backend headers. The connection identifier helps show when an upstream connection is reused.

The updated Python server uses HTTP version one point one and includes the response length. This lets the proxy reuse an open connection instead of opening a new one for every request.

## 3:15–5:15 — Failover, recovery, isolation, and health

**Do, in order:**

1. Stop the first backend:

   ```powershell
   docker compose stop backend1
   ```

2. Click **Send 10 Requests**. Show all ten responses from `backend2`, with HTTP **200** and **0 failed**.
3. Restart the backend:

   ```powershell
   docker compose start backend1
   ```

   Allow about five seconds for recovery. Confirm the container is healthy with `docker compose ps`, then send another batch. Show both IDs again. If recovery is still in progress, wait and repeat; describe the batch that actually appears.

4. Run these direct host-port checks:

   ```powershell
   curl.exe --connect-timeout 2 --max-time 3 http://127.0.0.1:3001/
   curl.exe --connect-timeout 2 --max-time 3 http://127.0.0.1:3002/
   docker compose ps
   ```

   Connection failures are expected here. Point out that backend `3000/tcp` entries are internal ports; neither backend has a published host mapping. The automated QA also checks the private backend IP boundary, because closed localhost ports alone do not establish full isolation.

5. Click **Check Gateway Health** and show **200 OK**. Inspect the response in Network and check Console for unexpected runtime errors.
6. Show a few Nginx routing-log entries:

   ```powershell
   docker compose logs --tail=15 nginx
   ```

### Say

Now I am stopping backend one while keeping Nginx running. I will send another ten requests. The remaining backend serves this batch, and the requests still return two hundred. There are no dropped requests in this measured test.

Next, I restart backend one and allow time for recovery. Both backend IDs appear again without restarting the gateway.

I will now try ports three thousand one and three thousand two directly. Those connections fail because the backends do not publish host ports. The automated tests also check direct access to their private addresses.

The gateway health check returns two hundred. This checks Nginx itself. Docker reports backend health separately, while Nginx detects upstream failures through actual requests and retries.

Here are the routing logs and browser checks. An internal failed upstream attempt can appear in the logs even when a retry gives the browser a successful response. I am checking the client responses and Console for unexpected errors.

## 5:15–6:30 — Conclusion and architecture lessons

**Show:** the README QA summary and the current evidence files. Use the results from the completed run; do not claim a test passed unless its recorded result confirms that.

### Say

This project shows how a load balancer can share requests and keep serving users when one backend stops. The private network also limits which services can communicate directly with the application instances.

The gateway gives us one place to control incoming traffic, but it is not a complete security system by itself. This local demonstration uses HTTP. It does not demonstrate TLS termination, and the single Nginx container and Docker host are still shared points of failure.

A production design would need to protect those parts too. Also, this test measures a specific failure using safe read requests. It does not promise zero loss for every possible crash.

I also kept the prompt, earlier configuration, corrected files, and test evidence together. That makes it possible to explain what changed and repeat the checks instead of relying on a screenshot alone.

My main lesson is to verify AI-generated infrastructure. I need to check the network connections, published ports, discovery settings, and actual test results. A configuration that starts successfully is only the beginning. Thank you for watching.

---

## Optional automated run outside the recording

From the application folder, the project's QA script can repeat its checks:

```powershell
py -3 qa_test.py
```

Use the README for its current options and evidence locations. The automated test does not replace the required screen-and-webcam video.

## Before submitting

- Confirm your final video lasts **5–7 minutes** and shows both your screen and face.
- Check that status codes, commands, and backend IDs are readable.
- Upload the video as **Unlisted or Public** and test its link.
- Replace `ADD_YOUR_VIDEO_LINK` in [SUBMISSION.md](SUBMISSION.md) with the real recording URL.
- Adjust the timestamps if your finished recording differs from the planned timing.
