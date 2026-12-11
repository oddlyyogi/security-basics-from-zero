import hashlib
import secrets
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import (
    encode_dss_signature)

P = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
G = (0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296,
     0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5)

def add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    (x1, y1), (x2, y2) = p1, p2
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if p1 == p2:
        m = (3 * x1 * x1 - 3) * pow(2 * y1, -1, P)
    else:
        m = (y2 - y1) * pow(x2 - x1, -1, P)
    x3 = (m * m - x1 - x2) % P
    return x3, (m * (x1 - x3) - y1) % P

def mul(k, point):
    result = None
    while k:
        if k & 1:
            result = add(result, point)
        point, k = add(point, point), k >> 1
    return result

def z(msg):
    return int.from_bytes(hashlib.sha256(msg).digest(), "big")

def sign(d, msg, k):
    r = mul(k, G)[0] % N
    return r, pow(k, -1, N) * (z(msg) + r * d) % N

d = secrets.randbelow(N - 1) + 1
k = secrets.randbelow(N - 1) + 1
m1, m2 = b"firmware 3.50", b"firmware 3.55"
r1, s1 = sign(d, m1, k)
r2, s2 = sign(d, m2, k)

public = ec.derive_private_key(d, ec.SECP256R1()).public_key()
for m, r, s in ((m1, r1, s1), (m2, r2, s2)):
    sig = encode_dss_signature(r, s)
    public.verify(sig, m, ec.ECDSA(hashes.SHA256()))
print("both signatures verify as real P-256 ECDSA")
print("same r in both signatures:", r1 == r2)

k_found = (z(m1) - z(m2)) * pow(s1 - s2, -1, N) % N
d_found = (s1 * k_found - z(m1)) * pow(r1, -1, N) % N
print("recovered the private key:", d_found == d)
