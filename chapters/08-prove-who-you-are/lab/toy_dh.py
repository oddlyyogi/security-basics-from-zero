import secrets

p, g = 23, 5
a = secrets.randbelow(p - 2) + 1
b = secrets.randbelow(p - 2) + 1
A = pow(g, a, p)
B = pow(g, b, p)
print(f"public: p = {p}, g = {g}, alice sends A = {A}, bob sends B = {B}")
print(f"alice computes B^a mod p = {pow(B, a, p)}")
print(f"bob computes   A^b mod p = {pow(A, b, p)}")
