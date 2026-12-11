import os
import sys
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ed25519, x25519
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

RAW = (serialization.Encoding.Raw, serialization.PublicFormat.Raw)

def raw(key):
    return key.public_key().public_bytes(*RAW)

def derive(mine, their_bytes):
    theirs = x25519.X25519PublicKey.from_public_bytes(their_bytes)
    shared = mine.exchange(theirs)
    hkdf = HKDF(hashes.SHA256(), 32, salt=None, info=b"corkboard sync")
    return hkdf.derive(shared)

class Office:
    def __init__(self, name):
        self.name = name
        self.identity = ed25519.Ed25519PrivateKey.generate()
        self.dh = x25519.X25519PrivateKey.generate()

    def hello(self):
        return raw(self.dh), self.identity.sign(raw(self.dh))

    def accept(self, hello, their_identity, check):
        public, signature = hello
        if check:
            their_identity.verify(signature, public)
        return derive(self.dh, public)

def run(attack, check):
    london, paris = Office("london"), Office("paris")
    mallory = Office("mallory")
    to_paris, to_london = london.hello(), paris.hello()
    if attack:
        to_paris = to_london = mallory.hello()
    try:
        k1 = london.accept(to_london, paris.identity.public_key(), check)
        k2 = paris.accept(to_paris, london.identity.public_key(), check)
    except InvalidSignature:
        return "handshake refused: signature does not match"
    nonce = os.urandom(12)
    note = AESGCM(k1).encrypt(nonce, b"Locker code 4417", None)
    if attack:
        k_mal = derive(mallory.dh, raw(london.dh))
        stolen = AESGCM(k_mal).decrypt(nonce, note, None)
        return f"mallory reads: {stolen.decode()}"
    read = AESGCM(k2).decrypt(nonce, note, None)
    return f"paris reads: {read.decode()}"

if __name__ == "__main__":
    attack = "--attack" in sys.argv
    check = "--check" in sys.argv
    print(run(attack, check))
