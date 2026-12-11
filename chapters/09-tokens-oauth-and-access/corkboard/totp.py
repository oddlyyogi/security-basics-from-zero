import base64
import hashlib
import hmac
import secrets
import struct
import time

def new_secret():
    return base64.b32encode(secrets.token_bytes(20)).decode()

def code(secret, at=None, digits=6, step=30):
    counter = int((time.time() if at is None else at) // step)
    key = base64.b32decode(secret)
    mac = hmac.new(key, struct.pack(">Q", counter), hashlib.sha1).digest()
    offset = mac[-1] & 0x0F
    number = int.from_bytes(mac[offset:offset + 4], "big") & 0x7FFFFFFF
    return str(number % 10 ** digits).zfill(digits)

def verify(secret, submitted):
    now = time.time()
    return any(hmac.compare_digest(code(secret, now + drift), submitted)
               for drift in (-30, 0, 30))
