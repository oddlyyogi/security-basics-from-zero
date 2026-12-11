from lab.sync import run

def test_plain_exchange_works():
    assert run(attack=False, check=True) == "paris reads: Locker code 4417"

def test_unsigned_exchange_is_open_to_mallory():
    assert run(attack=True, check=False).startswith("mallory reads")

def test_signed_exchange_refuses_mallory():
    assert run(attack=True, check=True).startswith("handshake refused")
