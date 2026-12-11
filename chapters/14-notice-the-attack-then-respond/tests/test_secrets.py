import pytest
from corkboard import mail

def test_mail_key_comes_from_the_environment(monkeypatch):
    monkeypatch.setenv("CORKBOARD_MAIL_KEY", "test-value")
    assert mail.send("bob", "hi") == {"to": "bob", "characters": 2}

def test_missing_key_fails_loudly(monkeypatch):
    monkeypatch.delenv("CORKBOARD_MAIL_KEY", raising=False)
    with pytest.raises(KeyError):
        mail.send("bob", "hi")

def test_no_key_literals_in_the_code():
    source = open("corkboard/mail.py").read()
    assert "MAIL_API_KEY =" not in source
