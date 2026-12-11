import hashlib
import sqlite3
import time
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

words = open("attacks/wordlist.txt").read().split()
db = sqlite3.connect("corkboard.db")
rows = db.execute("SELECT name, password_hash FROM users").fetchall()
ph = PasswordHasher()

def matches(stored, word):
    if stored.startswith("$argon2"):
        try:
            return ph.verify(stored, word)
        except VerifyMismatchError:
            return False
    return hashlib.sha256(word.encode()).hexdigest() == stored

start = time.perf_counter()
tries = 0
for name, stored in rows:
    for word in words:
        tries += 1
        if matches(stored, word):
            print(f"cracked {name}: {word}")
            break
secs = time.perf_counter() - start
print(f"{tries} guesses in {secs * 1000:.1f} ms")
