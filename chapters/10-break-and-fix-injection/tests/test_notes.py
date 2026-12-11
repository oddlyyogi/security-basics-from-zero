import os
import sqlite3
from corkboard import app as cork
from corkboard import crypto
from corkboard.passwords import hash_password

def test_private_note_is_stored_sealed(tmp_path, monkeypatch):
    key_file = tmp_path / "notes.key"
    key_file.write_bytes(os.urandom(32))
    monkeypatch.setattr(crypto, "KEY_FILE", str(key_file))
    conn = sqlite3.connect(tmp_path / "t.db")
    conn.executescript(open("corkboard/schema.sql").read())
    q = "INSERT INTO users (name, password_hash) VALUES (?, ?)"
    conn.execute(q, ("ann", hash_password("pw1")))
    conn.commit()
    monkeypatch.setattr(cork, "DB", str(tmp_path / "t.db"))
    client = cork.app.test_client()
    client.post("/login", data={"name": "ann", "password": "pw1"})
    with client.session_transaction() as session:
        session["csrf"] = "t0ken"
    form = {"body": "pin 9911", "private": "on", "csrf": "t0ken"}
    client.post("/notes", data=form)
    stored = conn.execute("SELECT body FROM notes").fetchone()[0]
    assert "9911" not in stored
    assert "pin 9911" in client.get("/").get_data(as_text=True)
