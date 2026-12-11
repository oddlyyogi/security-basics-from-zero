from pathlib import Path
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

ph = PasswordHasher()
DUMMY = ph.hash("not a real password")
LIST = Path(__file__).parent / "common-passwords.txt"
COMMON = set(LIST.read_text().split())

def hash_password(password):
    return ph.hash(password)

def check_password(stored, password):
    try:
        return ph.verify(stored, password)
    except (VerifyMismatchError, InvalidHashError):
        return False

def needs_rehash(stored):
    return ph.check_needs_rehash(stored)

def problems(password):
    found = []
    if len(password) < 15:
        found.append("use at least 15 characters")
    if password.lower() in COMMON:
        found.append("this password is on a list of common passwords")
    return found
