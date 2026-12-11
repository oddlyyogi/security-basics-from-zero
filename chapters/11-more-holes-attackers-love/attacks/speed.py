import hashlib
import time
from argon2 import PasswordHasher

def rate(fn, n):
    start = time.perf_counter()
    for i in range(n):
        fn(f"guess{i}")
    return n / (time.perf_counter() - start)

fast = rate(lambda w: hashlib.sha256(w.encode()).digest(), 200_000)
ph = PasswordHasher()
slow = rate(ph.hash, 20)
print(f"sha256:   {fast:,.0f} guesses per second")
print(f"argon2id: {slow:,.1f} guesses per second")
print(f"argon2id is {fast / slow:,.0f} times slower")
