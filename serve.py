#!/usr/bin/env python3
"""
Simple HTTP server to run the AI LLM Cost Calculator locally.

Usage:
    python serve.py [port]

Default port is 8000.
Open http://localhost:8000 in your browser.
"""

import http.server
import socketserver
import sys
import os

# Change to the script's directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Get port from command line or use default
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000

Handler = http.server.SimpleHTTPRequestHandler

print("=" * 60)
print("  AI LLM Cost Calculator Server")
print("=" * 60)
print(f"\nServer running at: http://localhost:{PORT}")
print("\nOpen this URL in your browser to use the calculator.")
print("Press Ctrl+C to stop the server.\n")

with socketserver.TCPServer(("", PORT), Handler) as httpd:
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\nServer stopped.")
        sys.exit(0)

# Made with Bob
