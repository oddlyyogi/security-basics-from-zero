import base64
import os
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

KEY_FILE = os.environ.get("CORKBOARD_KEY_FILE", "instance/notes.key")

def load_key():
    with open(KEY_FILE, "rb") as f:
        return f.read()

def context(owner):
    return f"corkboard private note, owner {owner}".encode()

def seal(key, owner, text):
    nonce = os.urandom(12)
    sealed = AESGCM(key).encrypt(nonce, text.encode(), context(owner))
    return base64.b64encode(nonce + sealed).decode()

def unseal(key, owner, blob):
    raw = base64.b64decode(blob)
    try:
        plain = AESGCM(key).decrypt(raw[:12], raw[12:], context(owner))
    except InvalidTag:
        return None
    return plain.decode()
