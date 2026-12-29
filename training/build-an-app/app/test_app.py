"""Tests for the starter app. No AI model is needed.

    python3 test_app.py
"""

import http.client
import json
import os
import re
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock
from urllib.parse import urlencode

import ai
import app


def start(handler):
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


class QuietApp(app.App):
    def log_message(self, *args):
        pass


class FakeModel(BaseHTTPRequestHandler):
    """Stands in for Ollama."""

    seen: list = []
    status = 200
    answer = {"choices": [{"message": {"content": "Happy to help!"}, "finish_reason": "stop"}]}

    def do_POST(self):
        FakeModel.seen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        self.send_response(FakeModel.status)
        self.end_headers()
        self.wfile.write(json.dumps(FakeModel.answer).encode())

    def log_message(self, *args):
        pass


class AppTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        for name, value in {"DATABASE": Path(folder.name) / "test.db", "OWNER_PASSWORD": "right"}.items():
            patch = mock.patch.object(app, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        self.server = start(QuietApp)
        self.model = start(FakeModel)
        for server in (self.server, self.model):
            self.addCleanup(server.server_close)
            self.addCleanup(server.shutdown)
        FakeModel.seen, FakeModel.status = [], 200
        settings = {"AI_BASE_URL": f"http://127.0.0.1:{self.model.server_port}/v1", "AI_REASONING": ""}
        patch = mock.patch.dict(os.environ, settings)
        patch.start()
        self.addCleanup(patch.stop)

    def visit(self, method, path, form=None, cookie=""):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=10)
        connection.request(method, path, urlencode(form or {}), {"Cookie": cookie})
        response = connection.getresponse()
        text = response.read().decode()
        connection.close()
        return response, text

    def send_request(self, message="Fix my bike", name="Ana", contact="ana@example.com"):
        return self.visit("POST", "/request", {"name": name, "contact": contact, "message": message})

    def sign_in(self):
        response, _ = self.visit("POST", "/login", {"password": "right"})
        cookie = response.getheader("Set-Cookie").split(";")[0]
        _, text = self.visit("GET", "/owner", cookie=cookie)
        found = re.search(r'name="token" value="([^"]+)"', text)
        return cookie, found.group(1) if found else "", text

    def test_customer_can_send_a_request(self):
        response, _ = self.send_request()
        self.assertEqual((response.status, response.getheader("Location")), (303, "/thanks"))
        self.assertIn("Fix my bike", self.sign_in()[2])

    def test_empty_and_long_answers_are_refused(self):
        self.assertEqual(self.send_request(message="  ")[0].status, 400)
        self.assertEqual(self.send_request(message="x" * 1001)[0].status, 400)
        self.assertEqual(self.send_request(message="x" * 30_000)[0].status, 413)
        self.assertEqual(app.all_requests(), [])

    def test_owner_page_needs_the_password(self):
        self.send_request()
        self.assertNotIn("Fix my bike", self.visit("GET", "/owner")[1])
        response, _ = self.visit("POST", "/login", {"password": "wrong"})
        self.assertEqual(response.status, 403)
        self.assertIsNone(response.getheader("Set-Cookie"))

    def test_owner_actions_need_sign_in_and_form_token(self):
        self.send_request()
        cookie, _, _ = self.sign_in()
        for action in ("save", "suggest", "delete"):
            with self.subTest(action=action):
                self.assertEqual(self.visit("POST", f"/owner/{action}", {"id": 1})[0].status, 403)
                self.assertEqual(self.visit("POST", f"/owner/{action}", {"id": 1}, cookie)[0].status, 403)
        self.assertEqual(len(app.all_requests()), 1)
        self.assertEqual(FakeModel.seen, [])

    def test_customer_text_cannot_add_code_to_the_page(self):
        self.send_request(message="<script>alert(1)</script>", name="'); DROP TABLE requests;--")
        text = self.sign_in()[2]
        self.assertNotIn("<script>", text)
        self.assertIn("&lt;script&gt;", text)
        self.assertEqual(len(app.all_requests()), 1)

    def test_ai_draft_is_saved_and_private_details_stay_home(self):
        self.send_request()
        cookie, token, _ = self.sign_in()
        self.visit("POST", "/owner/suggest", {"id": 1, "token": token}, cookie)
        self.assertEqual(app.get_request("1")["draft"], "Happy to help!")
        sent = json.dumps(FakeModel.seen)
        self.assertIn("Fix my bike", sent)
        self.assertNotIn("Ana", sent)
        self.assertNotIn("ana@example.com", sent)

    def test_app_keeps_working_when_the_ai_does_not(self):
        self.send_request()
        cookie, token, _ = self.sign_in()
        self.visit("POST", "/owner/save", {"id": 1, "token": token, "draft": "My own words"}, cookie)
        FakeModel.status = 429
        response, text = self.visit("POST", "/owner/suggest", {"id": 1, "token": token}, cookie)
        self.assertEqual(response.status, 502)
        self.assertIn("free limit", text)
        self.assertIn("My own words", text)

    def test_model_not_running(self):
        unused = "http://127.0.0.1:9/v1"
        with mock.patch.object(ai, "LOCAL_URL", unused), mock.patch.dict(os.environ, {"AI_BASE_URL": unused}):
            with self.assertRaisesRegex(ai.AIUnavailable, "Is it installed and running"):
                ai.suggest_reply("hello")

    def test_owner_can_delete(self):
        self.send_request()
        cookie, token, _ = self.sign_in()
        self.visit("POST", "/owner/delete", {"id": 1, "token": token}, cookie)
        self.assertEqual(app.all_requests(), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
