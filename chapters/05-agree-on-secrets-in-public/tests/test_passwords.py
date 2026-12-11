from corkboard.passwords import check_password, hash_password
from corkboard.passwords import needs_rehash, problems
from corkboard.invites import is_valid, sign

def test_hash_is_salted_and_checks():
    a = hash_password("letmein")
    b = hash_password("letmein")
    assert a != b
    assert a.startswith("$argon2id$")
    assert check_password(a, "letmein")
    assert not check_password(a, "letmein!")

def test_garbage_hash_is_just_false():
    assert not check_password("plain text", "plain text")

def test_current_hashes_need_no_rehash():
    assert not needs_rehash(hash_password("x" * 20))

def test_weak_passwords_are_refused():
    assert problems("letmein") == ["use at least 15 characters",
        "this password is on a list of common passwords"]
    assert problems("correct horse battery staple") == []

def test_invite_signature():
    key = b"k" * 32
    sig = sign(key, "erin")
    assert is_valid(key, "erin", sig)
    assert not is_valid(key, "mallory", sig)
