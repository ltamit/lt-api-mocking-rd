"""
Zero-dependency mock API server for the TestMu AI MITM demo.

Run:   python3 mock_server.py
Serves http://<your-mac-ip>:5000/  (and /status) returning:

    {"subscription": "free", "message": "hello from local mock server"}

Why local + HTTP first:
  The TestMu AI Tunnel egresses to your machine, so a local server needs
  nothing public. Starting over plain HTTP lets you prove the
  tunnel + mitmproxy path with NO TLS in the way -- if Phase 2 fails, you
  instantly know it's the certificate/CA layer and not the plumbing.

Point the app at:  http://localhost.lambdatest.com:5000/status
(the platform rewrites a bare 'localhost'; you can also use your Mac's
private IP, e.g. http://192.168.1.20:5000/status)

Change SUBSCRIPTION below to flip the baseline value the server returns.
mitmproxy's rewrite.py then overrides it to 'premium' in flight.
"""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json

HOST = "0.0.0.0"
PORT = 5001
SUBSCRIPTION = "free"          # baseline value the server returns
MESSAGE = "hello from local mock server"


class Handler(BaseHTTPRequestHandler):
    def _respond(self):
        body = json.dumps({"subscription": SUBSCRIPTION, "message": MESSAGE})
        payload = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    # Respond the same way on any path/method so the demo "just works".
    def do_GET(self):
        self._respond()

    def do_POST(self):
        self._respond()

    def log_message(self, fmt, *args):
        # Concise one-line access log so you can see the app hit the server.
        print(f"[mock] {self.command} {self.path} -> 200")


if __name__ == "__main__":
    print(f"[mock] serving on http://{HOST}:{PORT}  (subscription='{SUBSCRIPTION}')")
    print(f"[mock] try:   http://localhost.lambdatest.com:{PORT}/status")
    HTTPServer((HOST, PORT), Handler).serve_forever()
