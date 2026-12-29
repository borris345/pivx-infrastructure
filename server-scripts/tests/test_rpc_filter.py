"""Tests the filter against a pretend node:  python3 tests/test_rpc_filter.py"""
import http.client
import json
import socket
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "files"))
import rpc_filter as f  # noqa: E402

seen, busy, most_at_once = [], 0, 0
lock = threading.Lock()
EXAMPLES = {name: f.EXACT.get(name, ["x"] * counts[-1]) for name, counts in f.ALLOWED.items()}


class Node(BaseHTTPRequestHandler):
    def do_POST(self):
        global busy, most_at_once
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        with lock:
            seen.append((self.headers["Authorization"], body))
            busy += 1
            most_at_once = max(most_at_once, busy)
        if body["method"] == "getnextsuperblock":
            time.sleep(0.1)
        bad = body["method"] == "getblockhash"
        out = json.dumps({"result": None if bad else 42, "id": body["id"],
                          "error": {"code": -8, "message": "no"} if bad else None}).encode()
        with lock:
            busy -= 1
        self.send_response(500 if bad else 200)
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *args):
        pass


class PretendNode(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 64


class FilterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.node = PretendNode(("127.0.0.1", 0), Node)
        cls.srv = f.Server(0, {"public_auth": f.basic("u", "p"), "node_auth": f.basic("n", "secret"),
                               "node_port": cls.node.server_port})
        for s in (cls.node, cls.srv):
            threading.Thread(target=s.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        for s in (cls.node, cls.srv):
            s.shutdown()
            s.server_close()

    def setUp(self):
        seen.clear()
        self.conn = http.client.HTTPConnection("127.0.0.1", self.srv.server_port, timeout=10)
        self.addCleanup(self.conn.close)

    def call(self, body, login=("u", "p"), headers=None, conn=None):
        conn = conn or self.conn
        conn.request("POST", "/", body if isinstance(body, str) else json.dumps(body),
                     {"Authorization": f.basic(*login), **(headers or {})})
        r = conn.getresponse()
        return r.status, json.loads(r.read())

    @staticmethod
    def ask(method, *params):
        return {"id": 1, "method": method, "params": list(params)}

    def test_every_allowed_command_gets_through(self):
        self.assertEqual(len(f.ALLOWED), 17)
        for name, params in EXAMPLES.items():
            code, _ = self.call(self.ask(name, *params))
            self.assertEqual(code, 500 if name == "getblockhash" else 200, name)
        self.assertEqual([b["method"] for _, b in seen], list(EXAMPLES))
        self.assertTrue(all(auth == f.basic("n", "secret") for auth, _ in seen))

    def test_errors_from_the_node_are_passed_back(self):
        self.assertEqual(self.call(self.ask("getblockhash", -1))[1]["error"]["code"], -8)

    def test_other_commands_are_blocked(self):
        for name in ("stop", "dumpprivkey", "sendtoaddress", "addnode", "getpeerinfo", "help",
                     "GETINFO", "getinfo ", "", None, ["getinfo"]):
            self.assertEqual(self.call({"id": 1, "method": name, "params": []})[0], 403, name)
        self.assertEqual(seen, [])

    def test_harmful_values_are_blocked(self):
        for bad in (("mnsync", "reset"), ("mnsync",), ("mnsync", "status", "reset"), ("getfeeinfo", 5000000),
                    ("getfeeinfo", "200"), ("getrawtransaction", "x", 1), ("getinfo", 1),
                    ("sendrawtransaction", "x")):
            self.assertEqual(self.call(self.ask(*bad))[0], 403, bad)
        self.assertEqual(seen, [])

    def test_batches_bad_json_and_named_values_are_blocked(self):
        for body in ([self.ask("getinfo"), self.ask("stop")], "{oops", "[" * 200000, '"getinfo"',
                     {"method": "getinfo", "params": {}}):
            self.assertEqual(self.call(body)[0], 403)
        self.assertEqual(seen, [])

    def test_a_second_command_cannot_be_hidden(self):
        self.assertEqual(self.call('{"id":1,"method":"stop","method":"getinfo","params":[],"x":"stop"}')[0], 200)
        self.assertEqual(seen[0][1], {"version": "1.1", "id": 1, "method": "getinfo", "params": []})

    def test_wrong_login_is_refused(self):
        self.assertEqual(self.call(self.ask("getinfo"), ("u", "wrong"))[0], 401)
        self.assertEqual(seen, [])

    def test_huge_requests_are_refused(self):
        self.assertEqual(self.call("", headers={"Content-Length": str(f.MAX_BODY + 1)})[0], 413)

    def test_the_node_is_never_flooded(self):
        results = []

        def one():
            c = http.client.HTTPConnection("127.0.0.1", self.srv.server_port, timeout=20)
            results.append(self.call(self.ask("getnextsuperblock"), conn=c)[0])
            c.close()
        threads = [threading.Thread(target=one) for _ in range(40)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(results, [200] * 40)
        self.assertLessEqual(most_at_once, f.NODE_CALLS_AT_ONCE)

    def raw(self, text, finish=True):
        """Send exact bytes and return everything that comes back."""
        with socket.create_connection(("127.0.0.1", self.srv.server_port), timeout=10) as s:
            s.sendall(text.encode("latin-1"))
            if finish:
                s.shutdown(socket.SHUT_WR)
            return b"".join(iter(lambda: s.recv(65536), b"")).decode("latin-1")

    def test_unclear_request_sizes_are_refused(self):
        body = json.dumps(self.ask("getinfo"))
        head = f"POST / HTTP/1.1\r\nHost: x\r\nAuthorization: {f.basic('u', 'p')}\r\n"
        good = f"Content-Length: {len(body)}\r\n"
        for sizes in ("", "Content-Length: -5\r\n", "Content-Length: 1_0\r\n", "Content-Length: +10\r\n", "Content-Length: x\r\n",
                      good + good, good + "Content-Length: 3\r\n", good + "Transfer-Encoding: chunked\r\n",
                      "Transfer-Encoding: chunked\r\n", "Content-Length: " + "9" * 5000 + "\r\n"):
            reply = self.raw(head + sizes + "\r\n" + body)
            self.assertIn(reply.split("\r\n")[0].split()[1], ("400", "411", "413"), sizes[:60])
            self.assertEqual(reply.count("HTTP/1.1 "), 1, sizes[:60])  # one answer, then it hangs up
        self.assertEqual(seen, [])

    def test_a_request_cut_short_is_refused(self):
        head = f"POST / HTTP/1.1\r\nHost: x\r\nAuthorization: {f.basic('u', 'p')}\r\nContent-Length: 500\r\n\r\n"
        self.assertIn(" 400 ", self.raw(head + json.dumps(self.ask("getinfo"))).split("\r\n")[0])
        self.assertEqual(seen, [])

    def test_only_simple_values_are_passed_on(self):
        for params, rid in ((["a", ["b"]], 1), ([{"x": 1}], 1), ([[[[]]]], 1), (["a"], {"x": 1}), (["a"], [1])):
            body = {"id": rid, "method": "getrawtransaction", "params": params[-1:]}
            self.assertEqual(self.call(body)[0], 403, body)
        self.assertEqual(seen, [])

    def test_other_kinds_of_request_are_refused(self):
        for method in ("GET", "PUT", "DELETE", "OPTIONS"):
            self.conn.request(method, "/", headers={"Authorization": f.basic("u", "p")})
            r = self.conn.getresponse()
            r.read()
            self.assertEqual(r.status, 501, method)
            self.conn.close()
        self.assertEqual(seen, [])

    def test_it_still_works_after_a_lot_of_rubbish(self):
        for junk in ("\r\n\r\n", "nonsense\r\n\r\n", "POST / HTTP/9.9\r\n\r\n", "A" * 70000 + "\r\n\r\n",
                     "POST / HTTP/1.1\r\n" + "X: y\r\n" * 200 + "\r\n", "\x00\xff" * 500):
            try:
                self.raw(junk)
            except OSError:
                pass  # being cut off is a fine answer
        self.assertEqual(self.call(self.ask("getinfo"))[0], 200)

    def test_huge_numbers_and_deep_nesting(self):
        for body in ('{"id":1,"method":"getinfo","params":[' + "9" * 9000 + "]}", '{"id":' + "[" * 5000 + "]" * 5000 + "}"):
            self.assertEqual(self.call(body)[0], 403)
        self.assertEqual(seen, [])

    def test_node_down(self):
        port, self.srv.cfg["node_port"] = self.srv.cfg["node_port"], 1
        try:
            self.assertEqual(self.call(self.ask("getinfo"))[0], 502)
        finally:
            self.srv.cfg["node_port"] = port


if __name__ == "__main__":
    unittest.main()
