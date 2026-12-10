"""Stateless, dependency-free backend for the local Docker networking lab.

HTTP/1.1 and exact Content-Length permit real upstream connection reuse.
This small teaching server is not a general production web framework.
"""
import json
import os
import secrets
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

SERVER_ID = os.getenv("SERVER_ID", "unknown-backend")
HOSTNAME = socket.gethostname()
PORT = int(os.getenv("PORT", "3000"))


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "NetworkLab"
    sys_version = ""

    def setup(self):
        super().setup()
        self.connection.settimeout(15)
        # Diagnostic ID, not a credential: constant for this TCP stream.
        self.connection_id = secrets.token_hex(8)

    def do_GET(self):
        self.respond()

    def do_HEAD(self):
        self.respond(head_only=True)

    def respond(self, head_only=False):
        path = urlsplit(self.path).path
        if path == "/favicon.ico":
            self.send_response(204)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        body = {"status": "ok", "server": SERVER_ID,
                "hostname": HOSTNAME, "path": path}
        if path not in {"/", "/healthz"}:
            body.update(status="error", error="Not found")
            self.send_json(body, 404, head_only=head_only)
            return
        self.send_json(body, 200, head_only=head_only)

    def reject_unsafe_method(self):
        # An unread request body must not remain on a persistent connection.
        self.close_connection = True
        self.send_json({"error": "Only GET and HEAD are supported.",
                        "server": SERVER_ID}, 405)

    do_POST = reject_unsafe_method
    do_PUT = reject_unsafe_method
    do_PATCH = reject_unsafe_method
    do_DELETE = reject_unsafe_method

    def send_json(self, data, status, head_only=False):
        body = json.dumps(data, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Backend-ID", SERVER_ID)
        self.send_header("X-Backend-Connection", self.connection_id)
        if status == 405:
            self.send_header("Allow", "GET, HEAD")
            self.send_header("Connection", "close")
        self.end_headers()
        if not head_only:
            self.wfile.write(body)

    def log_message(self, format, *args):
        print(json.dumps({"server": SERVER_ID, "client": self.client_address[0],
                          "connection": self.connection_id,
                          "message": format % args}), flush=True)


class BoundedHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 64

    def __init__(self, *args, **kwargs):
        self.slots = threading.BoundedSemaphore(64)
        super().__init__(*args, **kwargs)

    def process_request(self, request, client_address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except BaseException:
            self.slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.slots.release()


if __name__ == "__main__":
    print(f"Starting {SERVER_ID} ({HOSTNAME}) on port {PORT}", flush=True)
    with BoundedHTTPServer(("0.0.0.0", PORT), Handler) as server:
        server.serve_forever()
