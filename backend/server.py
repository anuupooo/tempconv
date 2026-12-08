"""HTTP server: JSON API under /api, static frontend everywhere else.

Run:  python -m backend.server   (from the project root)
Uses only the Python standard library - nothing to install.
"""
from __future__ import annotations

import json
import math
import mimetypes
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .converter import convert_to_others, normalize_unit

FRONTEND = Path(__file__).resolve().parent.parent / "frontend"
MAX_BODY = 4096


class Handler(BaseHTTPRequestHandler):
    server_version = "TempConv/1.0"

    # ---- helpers ----
    def _json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _static(self, url_path: str) -> None:
        rel = "index.html" if url_path in ("", "/") else url_path.lstrip("/")
        target = (FRONTEND / rel).resolve()
        if FRONTEND not in target.parents and target != FRONTEND / "index.html":
            return self._json(403, {"error": "Forbidden"})  # blocks ../ traversal
        if not target.is_file():
            return self._json(404, {"error": "Not found"})
        data = target.read_bytes()
        ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", f"{ctype}; charset=utf-8" if ctype.startswith("text") or ctype.endswith("javascript") else ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    # ---- routes ----
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/api/health":
            return self._json(200, {"status": "ok"})
        if path.startswith("/api/"):
            return self._json(404, {"error": "Unknown endpoint"})
        self._static(path)

    def do_POST(self):
        if self.path.split("?")[0] != "/api/convert":
            return self._json(404, {"error": "Unknown endpoint"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= MAX_BODY:
                raise ValueError("Request body missing or too large.")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict) or "value" not in data or "unit" not in data:
                raise ValueError("Body must be JSON with 'value' and 'unit'.")
            if isinstance(data["value"], bool):
                raise ValueError("'value' must be a number.")
            try:
                value = float(data["value"])
            except (TypeError, ValueError):
                raise ValueError("'value' must be a number.") from None
            if not math.isfinite(value):
                raise ValueError("'value' must be a finite number.")
            unit = normalize_unit(data["unit"])
            results = convert_to_others(value, unit)
        except json.JSONDecodeError:
            return self._json(400, {"error": "Invalid JSON."})
        except ValueError as exc:
            return self._json(400, {"error": str(exc)})
        self._json(200, {"input": {"value": value, "unit": unit}, "results": results})

    def log_message(self, fmt, *args):
        if os.environ.get("TEMPCONV_QUIET") != "1":
            super().log_message(fmt, *args)


def run(host: str = "127.0.0.1", port: int = 8000) -> None:
    httpd = ThreadingHTTPServer((host, port), Handler)
    print(f"TempConv running at http://{host}:{port}  (Ctrl+C to stop)")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    run(os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", 8000)))
