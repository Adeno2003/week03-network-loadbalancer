"""Authenticated, owner-scoped check records shared by both backends."""
import hmac
import json
import os
import re
import sqlite3
from contextlib import closing
from urllib.parse import urlsplit

RECORD_PATH = re.compile(r"/api/checks/([a-z0-9-]{1,64})")
OWNERS = ("alice", "bob")
MAX_BODY = 4096


class CheckRoutes:
    def do_PUT(self):
        if not self.handle_checks("PUT", urlsplit(self.path).path):
            self.send_json({"error": "Not found"}, 404)

    def handle_checks(self, method, path):
        match = RECORD_PATH.fullmatch(path)
        if not match:
            return False

        tokens = [os.getenv(f"CHECKS_TOKEN_{owner.upper()}", "") for owner in OWNERS]
        if any(len(token) < 32 for token in tokens) or len(set(tokens)) != len(OWNERS):
            self.send_json({"error": "Check API credentials are not configured"}, 503)
            return True

        scheme, _, supplied = self.headers.get("Authorization", "").partition(" ")
        matches = [
            owner for owner, token in zip(OWNERS, tokens)
            if hmac.compare_digest(token.encode(), supplied.encode())
        ]
        if scheme.lower() != "bearer" or not matches:
            self.send_response(401)
            self.send_header("WWW-Authenticate", "Bearer")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return True

        owner, check_id = matches[0], match[1]
        if method == "PUT":
            note = self.read_note()
            if note is None:
                self.close_connection = True
                self.send_json({"error": "Expected a JSON note of 1–500 characters"}, 400)
                return True

        try:
            with closing(sqlite3.connect(
                os.environ.get("CHECKS_DB", "checks.sqlite3"), timeout=1
            )) as db, db:
                db.execute(
                    "CREATE TABLE IF NOT EXISTS checks "
                    "(owner TEXT NOT NULL, id TEXT NOT NULL, note TEXT NOT NULL, "
                    "PRIMARY KEY (owner, id))"
                )
                if method == "PUT":
                    db.execute(
                        "INSERT INTO checks (owner, id, note) VALUES (?, ?, ?) "
                        "ON CONFLICT (owner, id) DO UPDATE SET note = excluded.note",
                        (owner, check_id, note),
                    )
                record = db.execute(
                    "SELECT note FROM checks WHERE owner = ? AND id = ?",
                    (owner, check_id),
                ).fetchone()
        except sqlite3.Error:
            self.log_error("Check store operation failed")
            self.send_json({"error": "Check store unavailable"}, 503)
            return True

        if record is None:
            self.send_json({"error": "Check not found"}, 404)
        else:
            self.send_json({"id": check_id, "note": record[0], "server": self.server_id}, 200)
        return True

    def read_note(self):
        if self.headers.get_content_type() != "application/json":
            return None
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_BODY:
                return None
            payload = json.loads(self.rfile.read(length))
        except (ValueError, UnicodeError, TimeoutError):
            return None
        if not isinstance(payload, dict):
            return None
        note = payload.get("note")
        if isinstance(note, str) and note.strip() and len(note) <= 500:
            return note
        return None
