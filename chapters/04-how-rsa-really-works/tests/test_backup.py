import sqlite3
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from corkboard import backup

@pytest.fixture
def keys(tmp_path, monkeypatch):
    key = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    priv = tmp_path / "priv.pem"
    pub = tmp_path / "pub.pem"
    priv.write_bytes(key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption()))
    pub.write_bytes(key.public_key().public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo))
    monkeypatch.setattr(backup, "PRIVATE", str(priv))
    monkeypatch.setattr(backup, "PUBLIC", str(pub))
    return tmp_path

def make_db(path):
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE users (name TEXT, role TEXT)")
    conn.execute("INSERT INTO users VALUES ('bob', 'member')")
    conn.commit()
    conn.close()

def test_signed_backup_restores(keys):
    make_db(keys / "live.db")
    backup.create(str(keys / "live.db"), str(keys / "b.db"))
    backup.restore(str(keys / "b.db"), str(keys / "restored.db"))
    assert (keys / "restored.db").exists()

def test_tampered_backup_is_refused(keys):
    make_db(keys / "live.db")
    backup.create(str(keys / "live.db"), str(keys / "b.db"))
    conn = sqlite3.connect(keys / "b.db")
    conn.execute("UPDATE users SET role = 'admin'")
    conn.commit()
    conn.close()
    with pytest.raises(SystemExit):
        backup.restore(str(keys / "b.db"), str(keys / "restored.db"))
    assert not (keys / "restored.db").exists()
