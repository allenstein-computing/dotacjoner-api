"""Tests run against a local server that answers like the API, so they need no network and no key."""

import contextlib
import io
import json
import pathlib
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest import mock
from urllib.parse import parse_qs, urlparse

ROOT = pathlib.Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))
import dotacjoner  # noqa: E402

CALLS = [{"id": f"nabor-{n}", "title": f"Nabór {n}", "funder": "Urząd", "deadline": "2027-01-31"} for n in range(150)]


class Api(BaseHTTPRequestHandler):
    requests: list = []
    busy = 0

    def log_message(self, *args):
        pass

    def answer(self, status, body, **headers):
        self.send_response(status)
        for name, value in headers.items():
            self.send_header(name.replace("_", "-"), value)
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def do_GET(self):
        url = urlparse(self.path)
        query = {k: v[0] for k, v in parse_qs(url.query).items()}
        Api.requests.append((self.path, self.headers["Authorization"]))
        if Api.busy:
            Api.busy -= 1
            return self.answer(429, {"error": "rate_limited"}, Retry_After="0")
        if url.path.endswith("/moved"):
            return self.answer(302, {}, Location="http://example.com/")
        if url.path.endswith("/none"):
            return self.answer(404, {"error": "not_found"})
        if query.get("kto") == "xx":
            return self.answer(400, {"error": "invalid_parameter", "parameter": "kto"})
        start, size = int(query.get("offset", 0)), int(query.get("limit", 20))
        self.answer(200, {"data": CALLS[start : start + size], "total": len(CALLS)})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        Api.requests.append((self.path, body))
        self.answer(200, {"data": {"nabory": CALLS[:2]}})


class ClientTest(unittest.TestCase):
    def setUp(self):
        self.server = HTTPServer(("127.0.0.1", 0), Api)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.base = f"http://127.0.0.1:{self.server.server_port}/api/v1"
        Api.requests, Api.busy = [], 0

    def api(self, key="dk_test"):
        return dotacjoner.Dotacjoner(key, self.base)

    def test_search_sends_the_key_and_only_the_given_filters(self):
        self.assertEqual(self.api().search(kto="firmy", q=None, limit=3)["total"], 150)
        self.assertEqual(Api.requests, [("/api/v1/nabory?kto=firmy&limit=3", "Bearer dk_test")])

    def test_match_puts_the_company_number_in_the_body(self):
        self.api().match(firma="0000000000", cele=["innowacje"], koszt=None)
        self.assertEqual(Api.requests, [("/api/v1/dopasowanie", {"firma": "0000000000", "cele": ["innowacje"]})])

    def test_changes_reads_every_page(self):
        self.assertEqual(len({c["id"] for c in self.api().changes("2026-12-23")}), 150)
        self.assertEqual(len(Api.requests), 2)

    def test_changes_stops_after_one_page_for_the_demo_key(self):
        list(self.api("dk_demo").changes("2026-12-23"))
        self.assertEqual(len(Api.requests), 1)

    def test_error_names_the_wrong_parameter(self):
        with self.assertRaises(dotacjoner.ApiError) as caught:
            self.api().search(kto="xx")
        self.assertEqual((caught.exception.status, caught.exception.parameter), (400, "kto"))

    def test_waits_and_repeats_when_the_limit_is_reached(self):
        Api.busy = 1
        self.assertEqual(self.api().search()["total"], 150)
        Api.busy = 9
        with self.assertRaises(dotacjoner.ApiError) as caught:
            self.api().search()
        self.assertEqual(caught.exception.code, "rate_limited")

    def test_key_does_not_follow_a_redirect(self):
        with self.assertRaises(dotacjoner.ApiError) as caught:
            self.api().get("moved")
        self.assertEqual(caught.exception.status, 302)

    def test_key_needs_https(self):
        with self.assertRaises(ValueError):
            dotacjoner.Dotacjoner("dk_test", "http://dotacjoner.pl/api/v1")

    def test_id_can_not_change_the_address(self):
        self.api().get("../x?limit=1")
        self.assertEqual(Api.requests[0][0], "/api/v1/nabory/..%2Fx%3Flimit%3D1")

    def test_command_line(self):
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.object(dotacjoner.Dotacjoner.__init__, "__defaults__", (None, self.base, 30, 2)),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            self.assertEqual(dotacjoner.main(["szukaj", "--limit", "1"]), 0)
            self.assertEqual(dotacjoner.main(["pokaz", "none"]), 1)
        self.assertIn("Nabór 0", out.getvalue())
        self.assertIn("not_found", err.getvalue())


class FilesTest(unittest.TestCase):
    def test_client_uses_only_addresses_from_the_specification(self):
        spec = json.loads((ROOT / "openapi.json").read_text("utf-8"))
        self.assertEqual(spec["servers"][0]["url"], dotacjoner.BASE_URL)
        self.assertEqual(set(spec["paths"]), {"/nabory", "/dopasowanie", "/nabory/{id}"})

    def test_the_repository_is_a_plugin_marketplace(self):
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text("utf-8"))
        plugin = json.loads((ROOT / "plugin/.claude-plugin/plugin.json").read_text("utf-8"))
        self.assertEqual(market["plugins"][0]["name"], plugin["name"])
        self.assertTrue((ROOT / market["plugins"][0]["source"]).is_dir())


if __name__ == "__main__":
    unittest.main()
