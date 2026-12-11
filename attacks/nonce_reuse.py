import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

key = AESGCM.generate_key(bit_length=256)
nonce = os.urandom(12)
known = b"Release train leaves Friday 4pm"
secret = b"My locker code is 4417, shh!!!!"
c1 = AESGCM(key).encrypt(nonce, known, None)
c2 = AESGCM(key).encrypt(nonce, secret, None)

xor = bytes(a ^ b for a, b in zip(c1, c2))
recovered = bytes(a ^ b for a, b in zip(xor, known))
print("same nonce twice, attacker knows message 1")
print("recovered message 2:", recovered.decode())
