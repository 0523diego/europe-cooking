"""HTTP via curl only.

Python's urllib fails TLS verification behind some proxies (seen on macOS), while curl
uses the system trust store, so every request goes through curl. No curl -> clear error.
Identity: store endpoints get curl's own default User-Agent (what the original skill used;
Dia rejects unknown custom agents). Open Food Facts and Wikipedia ask clients to identify
themselves, so those calls pass ua=UA. No cookies, never a browser disguise, and a 401/403
is final (no retry with another identity). One retry on a transient 5xx.
"""
import json
import shutil
import subprocess
import threading
import time
from urllib.parse import urlparse

UA = "europe-cooking/1.0 (open-source meal-planning skill)"
TRACE = []                      # hosts requested in this run (shop.py --trace)
_rate_lock = threading.Lock()
_last_call = {}                 # host -> monotonic time of last request


class FetchError(Exception):
    def __init__(self, code, detail=""):
        super().__init__(code)
        self.code = code        # blocked | timeout | empty | badjson | http_<n> | no_curl
        self.detail = detail


def have_curl():
    return shutil.which("curl") is not None


def get_json(url, headers=None, min_interval=0.0, timeout=15, ua=None, _retry=True):
    """GET a JSON document. min_interval spaces requests to the same host (rate limits)."""
    if not have_curl():
        raise FetchError("no_curl")
    host = urlparse(url).hostname or ""
    if min_interval:
        with _rate_lock:
            wait = _last_call.get(host, 0) + min_interval - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            _last_call[host] = time.monotonic()
    TRACE.append(host)
    cmd = ["curl", "-s", "-m", str(timeout), "--compressed",
           "-H", "Accept: application/json", "-w", "\n%{http_code}", url]
    if ua:
        cmd[1:1] = ["-A", ua]
    for k, v in (headers or {}).items():
        cmd[1:1] = ["-H", f"{k}: {v}"]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 5).stdout
    except subprocess.TimeoutExpired:
        raise FetchError("timeout")
    body, _, code = out.rpartition("\n")
    if code in ("401", "403"):
        raise FetchError("blocked", code)
    if code == "429":
        raise FetchError("rate_limited")
    if code == "000":
        raise FetchError("timeout")
    if code.startswith("5") and _retry:
        time.sleep(1.5)
        return get_json(url, headers, min_interval, timeout, ua, _retry=False)
    if not code.startswith("2"):
        raise FetchError(f"http_{code}")
    if not body.strip():
        raise FetchError("empty")
    try:
        return json.loads(body)
    except json.JSONDecodeError:
        raise FetchError("badjson")
