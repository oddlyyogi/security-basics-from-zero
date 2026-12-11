import sqlite3
import pytest
from corkboard import app as cork
from corkboard import crypto
from corkboard.passwords import hash_password

@pytest.fixture
def client(tmp_path, monkeypatch):
    (tmp_path / "notes_key").write_bytes(b"k" * 32)
    monkeypatch.setattr(crypto, "KEY_FILE", str(tmp_path / "notes_key"))
    conn = sqlite3.connect(tmp_path / "t.db")
    conn.executescript(open("corkboard/schema.sql").read())
    q = "INSERT INTO users (name, password_hash, role) VALUES (?, ?, ?)"
    conn.execute(q, ("ann", hash_password("pw1"), "admin"))
    q = "INSERT INTO notes (owner, body) VALUES (1, ?)"
    conn.execute(q, ("<script>alert(1)</script>",))
    conn.commit()
    monkeypatch.setattr(cork, "DB", str(tmp_path / "t.db"))
    client = cork.app.test_client()
    client.post("/login", data={"name": "ann", "password": "pw1"})
    with client.session_transaction() as session:
        session["csrf"] = "t0ken"
    return client

def test_search_treats_quotes_as_text(client):
    attack = "x' UNION SELECT password_hash, name FROM users --"
    page = client.get("/search", query_string={"q": attack}).text
    assert "$argon2id$" not in page

def test_ping_refuses_anything_but_an_address(client):
    form = {"host": "127.0.0.1; ls", "csrf": "t0ken"}
    assert client.post("/admin/ping", data=form).status_code == 400

def test_notes_are_escaped_and_csp_is_set(client):
    page = client.get("/")
    assert "<script>alert(1)" not in page.text
    assert "&lt;script&gt;" in page.text
    assert "default-src 'self'" in page.headers["Content-Security-Policy"]

def test_delete_needs_the_csrf_token(client):
    assert client.post("/notes/1/delete").status_code == 403
    form = {"csrf": "t0ken"}
    assert client.post("/notes/1/delete", data=form).status_code == 302

def test_cross_site_post_is_refused(client):
    headers = {"Sec-Fetch-Site": "cross-site"}
    form = {"csrf": "t0ken", "body": "hi"}
    r = client.post("/notes", data=form, headers=headers)
    assert r.status_code == 403
