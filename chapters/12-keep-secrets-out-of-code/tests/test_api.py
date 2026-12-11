import sqlite3
import jwt
import pytest
from corkboard import app as cork
from corkboard import crypto, tokens
from corkboard.passwords import hash_password

@pytest.fixture
def client(tmp_path, monkeypatch):
    for name in ("jwt_key", "notes_key"):
        (tmp_path / name).write_bytes(b"k" * 32)
    monkeypatch.setattr(tokens, "KEY_FILE", str(tmp_path / "jwt_key"))
    monkeypatch.setattr(crypto, "KEY_FILE", str(tmp_path / "notes_key"))
    conn = sqlite3.connect(tmp_path / "t.db")
    conn.executescript(open("corkboard/schema.sql").read())
    q = "INSERT INTO users (name, password_hash, role) VALUES (?, ?, ?)"
    conn.execute(q, ("ann", hash_password("pw1"), "admin"))
    conn.execute(q, ("ben", hash_password("pw2"), "member"))
    sealed = crypto.seal(b"k" * 32, 1, "ann's secret")
    q = "INSERT INTO notes (owner, body, private) VALUES (?, ?, ?)"
    conn.execute(q, (1, sealed, 1))
    conn.commit()
    monkeypatch.setattr(cork, "DB", str(tmp_path / "t.db"))
    return cork.app.test_client()

def bearer(client, name, password):
    form = {"name": name, "password": password}
    token = client.post("/api/token", data=form).json["token"]
    return {"Authorization": "Bearer " + token}

def test_owner_reads_private_note(client):
    r = client.get("/api/notes/1", headers=bearer(client, "ann", "pw1"))
    assert r.json["body"] == "ann's secret"

def test_other_users_get_404_not_the_note(client):
    r = client.get("/api/notes/1", headers=bearer(client, "ben", "pw2"))
    assert r.status_code == 404

def test_member_cannot_list_users(client):
    r = client.get("/api/users", headers=bearer(client, "ben", "pw2"))
    assert r.status_code == 403

def test_unsigned_token_is_rejected(client):
    claims = {"sub": "1", "role": "admin", "aud": "corkboard-api",
              "iss": "corkboard", "exp": 9999999999}
    forged = jwt.encode(claims, key=None, algorithm="none")
    headers = {"Authorization": "Bearer " + forged}
    assert client.get("/api/users", headers=headers).status_code == 401

def test_token_without_expiry_is_rejected(client):
    claims = {"sub": "1", "role": "admin", "aud": "corkboard-api",
              "iss": "corkboard"}
    token = jwt.encode(claims, b"k" * 32, algorithm="HS256")
    headers = {"Authorization": "Bearer " + token}
    assert client.get("/api/users", headers=headers).status_code == 401
