import sqlite3
import pytest
from corkboard import app as cork

@pytest.fixture
def client(tmp_path, monkeypatch):
    conn = sqlite3.connect(tmp_path / "test.db")
    conn.executescript(open("corkboard/schema.sql").read())
    q = "INSERT INTO users (name, password, role) VALUES (?, ?, ?)"
    conn.executemany(q, [("ann", "pw1", "admin"), ("ben", "pw2", "member")])
    conn.commit()
    monkeypatch.setattr(cork, "DB", str(tmp_path / "test.db"))
    return cork.app.test_client()

def test_member_gets_403(client):
    client.post("/login", data={"name": "ben", "password": "pw2"})
    assert client.get("/admin").status_code == 403

def test_admin_gets_200(client):
    client.post("/login", data={"name": "ann", "password": "pw1"})
    assert client.get("/admin").status_code == 200
