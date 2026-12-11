import pickle
import sqlite3
import pytest
from corkboard import app as cork
from corkboard.preview import title_of
from corkboard.transfer import load_notes
from corkboard.passwords import hash_password

@pytest.mark.parametrize("url", [
    "http://127.0.0.1:6077/latest/meta-data/",
    "http://169.254.169.254/latest/meta-data/",
    "file:///etc/passwd",
    "http://localhost:6077/",
])
def test_preview_refuses_other_places(url):
    with pytest.raises(ValueError):
        title_of(url)

def test_import_accepts_json_list():
    assert load_notes(b'["hello", "world"]') == ["hello", "world"]

def test_import_never_unpickles():
    with pytest.raises(ValueError):
        load_notes(pickle.dumps(["hello"]))

def test_debug_is_off_and_headers_are_set():
    assert not cork.app.debug
    response = cork.app.test_client().get("/login")
    assert response.headers["X-Content-Type-Options"] == "nosniff"

def test_huge_notes_are_refused(tmp_path, monkeypatch):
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
    for size in (5_000, 5_000_000):
        form = {"body": "A" * size, "csrf": "t0ken"}
        assert client.post("/notes", data=form).status_code == 413
