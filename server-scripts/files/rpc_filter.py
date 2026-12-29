#!/usr/bin/env python3
"""Lets SPMT and PET4L use a PIVX node, and blocks everything else.

It listens on this server only. nginx sits in front of it for HTTPS and rate limits.
Settings come from /etc/pivx/rpc.env and /etc/pivx/filter.env.
"""
import base64
import hmac
import http.client
import json
import os
import re
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Every command SPMT and PET4L use, and how many values each one takes.
# None of them can move coins, read a key or change the node's settings.
ALLOWED = {
    "decodemasternodebroadcast": (1,),
    "getblockcount": (0,),
    "getblockhash": (1,),
    "getbudgetinfo": (0,),
    "getbudgetprojection": (0,),
    "getbudgetvotes": (1,),
    "getfeeinfo": (1,),
    "getinfo": (0,),
    "getmasternodecount": (0,),
    "getnextsuperblock": (0,),
    "getrawtransaction": (1,),
    "listmasternodes": (0, 1),
    "mnbudgetrawvote": (6,),
    "mnsync": (1,),
    "relaymasternodebroadcast": (1,),
    "sendrawtransaction": (2,),
    "verifymessage": (3,),
}
# With other values these two could disrupt the node: "mnsync reset" restarts its sync, and a big
# getfeeinfo makes it read millions of blocks. So only what the tools send is allowed.
EXACT = {"mnsync": ["status"], "getfeeinfo": [200]}
SIMPLE = (str, int, float, bool, type(None))
MAX_BODY = 1_000_000
NODE_CALLS_AT_ONCE = 8


def basic(user, password):
    return "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()


def check(body):
    """Return (request, None) if it is allowed, or (None, reason) if not."""
    try:
        req = json.loads(body)
    except (ValueError, RecursionError):
        return None, "invalid JSON"
    if not isinstance(req, dict):
        return None, "send one request at a time"
    method, params = req.get("method"), req.get("params", [])
    if not isinstance(method, str) or method not in ALLOWED:
        return None, "command not allowed"
    if not isinstance(params, list) or len(params) not in ALLOWED[method]:
        return None, "wrong number of values for this command"
    # The tools only ever send plain text, numbers and true or false.
    if not all(isinstance(value, SIMPLE) for value in [*params, req.get("id")]):
        return None, "only simple values are allowed"
    if params != EXACT.get(method, params):
        return None, "value not allowed for this command"
    # Only these fields are passed on, so nothing can be hidden in the request.
    return {"version": "1.1", "id": req.get("id"), "method": method, "params": params}, None


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "pivx-rpc-filter"
    sys_version = ""
    timeout = 30

    def reply(self, code, data, close=False):
        if not isinstance(data, bytes):
            data = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        if code == 401:
            self.send_header("WWW-Authenticate", 'Basic realm="pivx"')
        if close:
            self.send_header("Connection", "close")
            self.close_connection = True
        self.end_headers()
        self.wfile.write(data)

    def fail(self, code, message, close=False):
        self.reply(code, {"result": None, "id": None,
                          "error": {"code": -32600, "message": message}}, close)

    def do_POST(self):
        cfg = self.server.cfg
        # The size must be one plain number, so there is no doubt where a request ends.
        sizes = self.headers.get_all("Content-Length", [])
        if len(sizes) != 1 or not re.fullmatch("[0-9]{1,9}", sizes[0]) or "Transfer-Encoding" in self.headers:
            return self.fail(411, "one Content-Length is required", close=True)
        length = int(sizes[0])
        if length > MAX_BODY:
            return self.fail(413, "request too large", close=True)
        body = self.rfile.read(length)
        if len(body) != length:
            return self.fail(400, "the request was cut short", close=True)
        given = self.headers.get("Authorization", "").encode()
        if not hmac.compare_digest(given, cfg["public_auth"].encode()):
            return self.fail(401, "wrong login")
        req, reason = check(body)
        if req is None:
            return self.fail(403, reason)
        if not self.server.slots.acquire(timeout=20):
            return self.fail(503, "server is busy, try again")
        try:
            status, data = self.ask_node(cfg, req)
        except (OSError, http.client.HTTPException):
            return self.fail(502, "the PIVX node is not answering")
        finally:
            self.server.slots.release()
        if status in (401, 403):
            return self.fail(502, "the server's own login to the node is wrong")
        self.reply(status, data)

    @staticmethod
    def ask_node(cfg, req):
        conn = http.client.HTTPConnection("127.0.0.1", cfg["node_port"], timeout=60)
        try:
            conn.request("POST", "/", json.dumps(req), {
                "Authorization": cfg["node_auth"], "Content-Type": "application/json"})
            resp = conn.getresponse()
            return resp.status, resp.read()
        finally:
            conn.close()

    def log_message(self, fmt, *args):
        pass  # keep no record of who asked what


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 64

    def __init__(self, port, cfg):
        super().__init__(("127.0.0.1", port), Handler)
        self.cfg = cfg
        self.slots = threading.BoundedSemaphore(NODE_CALLS_AT_ONCE)


def main():
    env = os.environ
    try:
        cfg = {"public_auth": basic(env["PUBLIC_USER"], env["PUBLIC_PASSWORD"]),
               "node_auth": basic(env["NODE_USER"], env["NODE_PASSWORD"]),
               "node_port": int(env["NODE_PORT"])}
        port = int(env["LISTEN_PORT"])
    except KeyError as e:
        sys.exit(f"Missing setting: {e.args[0]}")
    Server(port, cfg).serve_forever()


if __name__ == "__main__":
    main()
