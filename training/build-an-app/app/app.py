"""Request Desk: a small starter app for class.

Customers fill in a form. The owner signs in, reads the requests, and can ask a
free AI model to draft a reply. The app never sends anything by itself.

    python3 app.py            then open http://localhost:8000

Uses only Python. Made for learning, on your own computer. Read "Before you put
it online" in README.md before anyone else uses it.
"""

from __future__ import annotations

import hmac
import html
import os
import secrets
import sqlite3
from contextlib import closing
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

import ai

BUSINESS_NAME = "My Small Business"
DATABASE = Path(__file__).with_name("requests.db")
OWNER_PASSWORD = os.environ.get("OWNER_PASSWORD") or secrets.token_urlsafe(8)
MAX_BODY = 20_000
LIMITS = {"name": 80, "contact": 120, "message": 1000}  # longest text allowed in each box

sessions: dict = {}  # cookie value -> form token. Empties when the app restarts.


# ---------------------------------------------------------------- Saving data


def database() -> sqlite3.Connection:
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS requests (
        id INTEGER PRIMARY KEY,
        created TEXT DEFAULT CURRENT_TIMESTAMP,
        name TEXT NOT NULL,
        contact TEXT NOT NULL,
        message TEXT NOT NULL,
        draft TEXT NOT NULL DEFAULT '')""")
    return db


def add_request(name: str, contact: str, message: str) -> None:
    with closing(database()) as db, db:
        # The question marks keep customer text from being run as a database command
        db.execute("INSERT INTO requests (name, contact, message) VALUES (?, ?, ?)",
                   (name, contact, message))


def all_requests() -> list:
    with closing(database()) as db:
        return db.execute("SELECT * FROM requests ORDER BY id DESC").fetchall()


def get_request(request_id: str):
    with closing(database()) as db:
        return db.execute("SELECT * FROM requests WHERE id = ?", (request_id,)).fetchone()


def save_draft(request_id: str, draft: str) -> None:
    with closing(database()) as db, db:
        db.execute("UPDATE requests SET draft = ? WHERE id = ?", (draft, request_id))


def delete_request(request_id: str) -> None:
    with closing(database()) as db, db:
        db.execute("DELETE FROM requests WHERE id = ?", (request_id,))


def check_form(form: dict) -> list:
    """Return a list of problems with a customer's request."""
    problems = []
    for field, limit in LIMITS.items():
        value = form.get(field, "")
        if not value:
            problems.append(f"Please fill in your {field}.")
        elif len(value) > limit:
            problems.append(f"Your {field} is too long. The limit is {limit} characters.")
    return problems


# ---------------------------------------------------------------- Pages

STYLE = """
body { font-family: system-ui, sans-serif; max-width: 42rem; margin: 2rem auto; padding: 0 1rem;
       color: #1c2733; background: #f6f8fa; line-height: 1.5; }
h1 { color: #0f3460; }
label { display: block; margin-top: 1rem; font-weight: 600; }
input, textarea { width: 100%; padding: .6rem; font: inherit; box-sizing: border-box;
                  border: 1px solid #7a8794; border-radius: 6px; }
button { margin-top: .8rem; padding: .6rem 1rem; font: inherit; border: 0; border-radius: 6px;
         background: #0f3460; color: white; cursor: pointer; }
.card { background: white; border: 1px solid #d5dbe1; border-radius: 8px; padding: 1rem; margin: 1rem 0; }
.problem { background: #fdecea; border-left: 4px solid #b3261e; padding: .6rem 1rem; }
"""


def safe(text) -> str:
    """Make text safe to show on a page, so nobody can add their own code to it."""
    return html.escape(str(text), quote=True)


def page(title: str, content: str) -> str:
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{safe(title)}</title><style>{STYLE}</style></head>
<body><h1>{safe(title)}</h1>{content}</body></html>"""


def problem_box(problems: list) -> str:
    return "".join(f'<p class="problem" role="alert">{safe(p)}</p>' for p in problems)


def customer_page(form: dict, problems: list) -> str:
    return page(BUSINESS_NAME, f"""{problem_box(problems)}
<p>Tell us what you need, and we will get back to you.</p>
<form method="post" action="/request">
<label for="name">Your name</label>
<input id="name" name="name" maxlength="{LIMITS['name']}" value="{safe(form.get('name', ''))}" required>
<label for="contact">Email or phone</label>
<input id="contact" name="contact" maxlength="{LIMITS['contact']}" value="{safe(form.get('contact', ''))}" required>
<label for="message">What do you need?</label>
<textarea id="message" name="message" rows="5" maxlength="{LIMITS['message']}" required>{safe(form.get('message', ''))}</textarea>
<button>Send request</button></form>""")


def login_page(problems: list) -> str:
    return page("Owner sign-in", f"""{problem_box(problems)}
<form method="post" action="/login"><label for="password">Password</label>
<input id="password" name="password" type="password" required><button>Sign in</button></form>""")


def owner_page(form_token: str, problems: list) -> str:
    cards = []
    for row in all_requests():
        hidden = (f'<input type="hidden" name="id" value="{row["id"]}">'
                  f'<input type="hidden" name="token" value="{form_token}">')
        cards.append(f"""<div class="card">
<strong>{safe(row['name'])}</strong> ({safe(row['contact'])})<br><small>{safe(row['created'])} UTC</small>
<p>{safe(row['message'])}</p>
<form method="post" action="/owner/save">{hidden}
<label for="draft{row['id']}">Draft reply (check it, then copy it into your email)</label>
<textarea id="draft{row['id']}" name="draft" rows="4">{safe(row['draft'])}</textarea>
<button>Save draft</button>
<button formaction="/owner/suggest">Suggest a reply with AI</button>
<button formaction="/owner/delete">Delete</button></form></div>""")
    return page("Requests", problem_box(problems) + ("".join(cards) or "<p>No requests yet.</p>"))


# ---------------------------------------------------------------- Web server


class App(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/":
            self.show(customer_page({}, []))
        elif self.path == "/thanks":
            self.show(page("Thank you", '<p>We have your request.</p><p><a href="/">Send another</a></p>'))
        elif self.path == "/owner":
            token = self.form_token()
            self.show(owner_page(token, []) if token else login_page([]))
        else:
            self.show(page("Page not found", '<p><a href="/">Go to the start</a></p>'), 404)

    def do_POST(self) -> None:
        form = self.read_form()
        if form is None:
            self.show(page("Too much text", "<p>Please send a shorter message.</p>"), 413)
        elif self.path == "/request":
            problems = check_form(form)
            if problems:
                self.show(customer_page(form, problems), 400)
            else:
                add_request(form["name"], form["contact"], form["message"])
                self.go_to("/thanks")
        elif self.path == "/login":
            self.sign_in(form)
        elif self.path.startswith("/owner/"):
            self.owner_action(form)
        else:
            self.show(page("Page not found", ""), 404)

    def sign_in(self, form: dict) -> None:
        if not hmac.compare_digest(form.get("password", "").encode(), OWNER_PASSWORD.encode()):
            self.show(login_page(["That password is not right."]), 403)
            return
        cookie = secrets.token_urlsafe(32)
        sessions[cookie] = secrets.token_urlsafe(32)
        self.go_to("/owner", f"session={cookie}; HttpOnly; SameSite=Strict; Path=/")

    def owner_action(self, form: dict) -> None:
        token = self.form_token()
        # Both must match: the sign-in cookie, and the token hidden in our own form
        if not token or not hmac.compare_digest(form.get("token", "").encode(), token.encode()):
            self.show(login_page(["Please sign in first."]), 403)
            return
        row = get_request(form.get("id", ""))
        if row is None:
            self.show(owner_page(token, ["That request no longer exists."]), 404)
            return
        if self.path == "/owner/save":
            save_draft(row["id"], form.get("draft", ""))
        elif self.path == "/owner/delete":
            delete_request(row["id"])
        elif self.path == "/owner/suggest":
            try:
                save_draft(row["id"], ai.suggest_reply(row["message"]))
            except ai.AIUnavailable as problem:
                self.show(owner_page(token, [str(problem)]), 502)
                return
        self.go_to("/owner")

    # Helpers

    def form_token(self):
        """Return this owner's form token, or None if nobody is signed in."""
        cookie = SimpleCookie(self.headers.get("Cookie", "")).get("session")
        return sessions.get(cookie.value) if cookie else None

    def read_form(self):
        try:
            size = int(self.headers.get("Content-Length", 0))
        except ValueError:
            return None
        if not 0 <= size <= MAX_BODY:
            return None
        fields = parse_qs(self.rfile.read(size).decode("utf-8", "replace"))
        return {name: values[0].strip() for name, values in fields.items()}

    def show(self, content: str, status: int = 200) -> None:
        body = content.encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def go_to(self, place: str, cookie: str = "") -> None:
        self.send_response(303)
        self.send_header("Location", place)
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.send_header("Content-Length", "0")
        self.end_headers()


def main() -> None:
    # 127.0.0.1 means that only this computer can open the app
    server = ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("PORT", "8000"))), App)
    print(f"Customer page: http://localhost:{server.server_port}")
    print(f"Owner page:    http://localhost:{server.server_port}/owner")
    if not os.environ.get("OWNER_PASSWORD"):
        print(f"Owner password for this run: {OWNER_PASSWORD}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
