from math import lcm

p, q = 61, 53
n = p * q
lam = lcm(p - 1, q - 1)
e = 17
d = pow(e, -1, lam)
print(f"n = {n}, lambda = {lam}, e = {e}, d = {d}")

m = 65
c = pow(m, e, n)
print(f"encrypt {m} -> {c}, decrypt -> {pow(c, d, n)}")
print(f"encrypt {m} again -> {pow(m, e, n)} (always the same)")

forged = (c * pow(2, e, n)) % n
print(f"attacker multiplies the ciphertext by 2^e: {forged}")
print(f"owner decrypts it -> {pow(forged, d, n)} (= 2 x {m})")
