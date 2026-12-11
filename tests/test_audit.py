import json
import pytest
from corkboard import audit

@pytest.fixture
def log(tmp_path, monkeypatch):
    path = tmp_path / "security.jsonl"
    monkeypatch.setattr(audit, "LOG", str(path))
    return path

def test_events_are_json_lines_in_utc(log):
    audit.event("login_failure", name="bob", ip="127.0.0.1")
    entry = json.loads(log.read_text())
    assert entry["event"] == "login_failure"
    assert entry["time"].endswith("Z")

def test_secret_fields_are_refused(log):
    with pytest.raises(ValueError):
        audit.event("login_failure", name="bob", password="letmein")

def test_chain_links_each_entry_to_the_last(log):
    audit.event("a")
    audit.event("b")
    first, second = [json.loads(x) for x in log.read_text().splitlines()]
    assert first["prev"] == "0" * 64
    assert second["prev"] == first["hash"]
