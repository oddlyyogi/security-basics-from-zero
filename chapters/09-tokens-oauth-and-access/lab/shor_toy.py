from math import gcd

N, a = 15, 7
r = 1
while pow(a, r, N) != 1:
    r += 1
print(f"{a}^x mod {N} repeats every r = {r} steps")
half = pow(a, r // 2)
print(f"gcd({half} - 1, {N}) = {gcd(half - 1, N)}")
print(f"gcd({half} + 1, {N}) = {gcd(half + 1, N)}")
