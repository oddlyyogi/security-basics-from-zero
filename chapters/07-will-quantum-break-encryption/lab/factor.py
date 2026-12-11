import math
import random
import time

def is_prime(n, rounds=20):
    if n < 4:
        return n in (2, 3)
    d, s = n - 1, 0
    while d % 2 == 0:
        d, s = d // 2, s + 1
    for _ in range(rounds):
        x = pow(random.randrange(2, n - 1), d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True

def prime(bits):
    while True:
        p = random.getrandbits(bits) | (1 << bits - 1) | 1
        if is_prime(p):
            return p

def rho(n):
    x = y = 2
    c, d = random.randrange(1, n), 1
    while d == 1:
        x = (x * x + c) % n
        y = (y * y + c) % n
        y = (y * y + c) % n
        d = math.gcd(abs(x - y), n)
    return d if d != n else rho(n)

random.seed(2026)
for bits in (32, 48, 64, 80, 96, 104):
    n = prime(bits // 2) * prime(bits // 2)
    start = time.perf_counter()
    f = rho(n)
    secs = time.perf_counter() - start
    print(f"{bits:3} bit n = {f} x {n // f}  in {secs:8.3f} s")
