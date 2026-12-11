import os
from corkboard.crypto import seal, unseal

KEY = os.urandom(32)

def test_round_trip():
    blob = seal(KEY, 3, "locker 4417")
    assert "4417" not in blob
    assert unseal(KEY, 3, blob) == "locker 4417"

def test_same_text_never_looks_the_same():
    assert seal(KEY, 3, "hi") != seal(KEY, 3, "hi")

def test_tampering_is_detected():
    blob = bytearray(seal(KEY, 3, "locker 4417").encode())
    blob[-6] = ord("A") if blob[-6] != ord("A") else ord("B")
    assert unseal(KEY, 3, blob.decode()) is None

def test_note_cannot_move_to_another_owner():
    assert unseal(KEY, 2, seal(KEY, 3, "locker 4417")) is None

def test_wrong_key_fails():
    assert unseal(os.urandom(32), 3, seal(KEY, 3, "x")) is None
