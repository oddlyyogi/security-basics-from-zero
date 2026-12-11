import hashlib
import json
import os
import threading
from datetime import datetime, timezone

LOG = os.environ.get("CORKBOARD_SECURITY_LOG", "logs/security.jsonl")
NEVER = ("password", "token", "code", "secret", "key", "cookie")
lock = threading.Lock()

def digest(entry):
    data = json.dumps(entry, sort_keys=True).encode()
    return hashlib.sha256(data).hexdigest()

def last_hash():
    try:
        with open(LOG) as f:
            lines = f.read().splitlines()
    except FileNotFoundError:
        return "0" * 64
    return json.loads(lines[-1])["hash"] if lines else "0" * 64

def event(kind, **fields):
    for field in fields:
        if any(word in field for word in NEVER):
            raise ValueError(f"refusing to log a field called {field}")
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with lock:
        entry = {"time": now.replace("+00:00", "Z"), "event": kind,
                 **fields, "prev": last_hash()}
        entry["hash"] = digest(entry)
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        with open(LOG, "a") as f:
            f.write(json.dumps(entry) + "\n")
