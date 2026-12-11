import sqlite3
import pytest
from corkboard import app as cork
from corkboard import totp
from corkboard.passwords import hash_password

SECRET = totp.new_secret()

@pytest.fixture
def client(tmp_path, monkeypatch):
    conn = sqlite3.connect(tmp_path / "t.db")
    conn.executescript(open("corkboard/schema.sql").read())
    q = ("INSERT INTO users (name, password_hash, totp_secret) "
         "VALUES (?, ?, ?)")
    conn.execute(q, ("ann", hash_password("pw1"), None))
    conn.execute(q, ("tom", hash_password("pw2"), SECRET))
    conn.commit()
    monkeypatch.setattr(cork, "DB", str(tmp_path / "t.db"))
    return cork.app.test_client()

def login(client, name, password, code=""):
    data = {"name": name, "password": password, "code": code}
    return client.post("/login", data=data).status_code

def test_rfc_6238_test_vector():
    key = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"  # gitleaks:allow
    assert totp.code(key, at=59, digits=8) == "94287082"
    assert totp.code(key, at=1111111109, digits=8) == "07081804"

def test_sixth_attempt_is_throttled(client):
    for _ in range(5):
        assert login(client, "ann", "wrong") == 401
    assert login(client, "ann", "pw1") == 429

def test_success_clears_the_counter(client):
    login(client, "ann", "wrong")
    assert login(client, "ann", "pw1") == 302

def test_second_factor_is_required(client):
    assert login(client, "tom", "pw2") == 401
    assert login(client, "tom", "pw2", totp.code(SECRET)) == 302

def test_session_cookie_flags(client):
    data = {"name": "ann", "password": "pw1"}
    response = client.post("/login", data=data)
    cookie = response.headers["Set-Cookie"]
    assert cookie.startswith("__Host-session=")
    for flag in ("Secure", "HttpOnly", "SameSite=Lax", "Path=/"):
        assert flag in cookie
