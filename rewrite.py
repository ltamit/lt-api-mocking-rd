"""
mitmproxy response-rewrite hook for the MITM Demo app.

Run:   mitmdump -s rewrite.py --listen-port 8080

It flips the "subscription" field in the JSON response from whatever the
server returned to "premium". The demo app then shows a green PREMIUM banner
without any change to the app itself.

Adjust TARGET_HOST / TARGET_PATH to match the endpoint your app calls.
Leave them empty to rewrite EVERY JSON response (handy for a quick demo).
"""
import json
from mitmproxy import http

TARGET_HOST = ""   # e.g. "run.mocky.io"  (empty = match any host)
TARGET_PATH = ""   # e.g. "/v3/abc-123"    (empty = match any path)


def response(flow: http.HTTPFlow) -> None:
    if TARGET_HOST and TARGET_HOST not in flow.request.pretty_host:
        return
    if TARGET_PATH and TARGET_PATH not in flow.request.path:
        return

    try:
        data = json.loads(flow.response.get_text())
    except Exception:
        return

    if isinstance(data, dict) and "subscription" in data:
        original = data.get("subscription")
        data["subscription"] = "premium"
        data["message"] = f"MOCKED by mitmproxy (was: {original})"
        flow.response.set_text(json.dumps(data))
        flow.response.headers["x-mocked-by"] = "mitmproxy"
