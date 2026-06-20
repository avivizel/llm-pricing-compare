#!/usr/bin/env python3
"""
Simple HTTP server to run the AI LLM Cost Calculator locally.

Usage:
    python serve.py [port]

Default port is 8000.
Open http://localhost:8000 in your browser.
"""

from __future__ import annotations

import http.server
import json
import os
import socketserver
import sys
from pathlib import Path
from typing import Callable

from api_models import build_api_response

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_PRICING_FILE = SCRIPT_DIR / "pricing.json"


def create_handler(
    pricing_path: Path | None = None,
    api_response_builder: Callable[[Path], tuple[int, dict]] | None = None,
) -> type[http.server.SimpleHTTPRequestHandler]:
    """Build a request handler with optional pricing path override (for tests)."""
    resolved_pricing = pricing_path or DEFAULT_PRICING_FILE
    response_builder = api_response_builder or build_api_response

    class PricingRequestHandler(http.server.SimpleHTTPRequestHandler):
        def do_GET(self) -> None:
            if self.path.split("?", 1)[0] == "/api/models":
                self._serve_api_models()
                return
            super().do_GET()

        def _serve_api_models(self) -> None:
            status_code, payload = response_builder(resolved_pricing)
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status_code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args) -> None:
            if self.path.startswith("/api/models"):
                return
            super().log_message(format, *args)

    return PricingRequestHandler


def main() -> None:
    os.chdir(SCRIPT_DIR)
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    handler = create_handler()

    print("=" * 60)
    print("  AI LLM Cost Calculator Server")
    print("=" * 60)
    print(f"\nServer running at: http://localhost:{port}")
    print(f"API endpoint: http://localhost:{port}/api/models")
    print("\nOpen this URL in your browser to use the calculator.")
    print("Press Ctrl+C to stop the server.\n")

    with socketserver.TCPServer(("", port), handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\nServer stopped.")
            sys.exit(0)


if __name__ == "__main__":
    main()
