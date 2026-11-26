"""Minimal stdlib HTTP service. NO AUTHENTICATION: bind to localhost or put behind an OIDC proxy."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .assessment import run_assessment
from .reports import to_html, to_json

MAX_BODY = 5 * 1024 * 1024


def make_handler(state: dict):
    class H(BaseHTTPRequestHandler):
        def _send(self, code, body, ctype):
            data = body.encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/healthz":
                return self._send(200, "ok", "text/plain")
            if self.path == "/api/results":
                return self._send(200, to_json(state["assessment"]), "application/json")
            if self.path in ("/", "/index.html"):
                return self._send(200, to_html(state["assessment"]), "text/html; charset=utf-8")
            self._send(404, "not found", "text/plain")

        def do_POST(self):
            if self.path != "/api/assess":
                return self._send(404, "not found", "text/plain")
            n = int(self.headers.get("Content-Length", 0))
            if n > MAX_BODY:
                return self._send(413, "payload too large", "text/plain")
            try:
                body = json.loads(self.rfile.read(n))
                docs = body if isinstance(body, list) else [body]
                self._send(200, to_json(run_assessment(docs, state.get("waivers", []))), "application/json")
            except (ValueError, KeyError, TypeError) as exc:
                self._send(400, json.dumps({"error": str(exc)}), "application/json")

        def log_message(self, fmt, *args):
            pass
    return H


def serve(assessment: dict, waivers, host: str, port: int):
    srv = ThreadingHTTPServer((host, port), make_handler({"assessment": assessment, "waivers": waivers}))
    print(f"serving dashboard on http://{host}:{port}  (no auth - do not expose publicly)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
