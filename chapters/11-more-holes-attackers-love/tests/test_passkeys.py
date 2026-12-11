import json
from corkboard import app as cork

def test_register_needs_a_signed_in_user():
    client = cork.app.test_client()
    assert client.post("/passkeys/register/options").status_code == 401

def test_login_options_name_our_site():
    client = cork.app.test_client()
    response = client.post("/passkeys/login/options")
    options = json.loads(response.get_data(as_text=True))
    assert options["rpId"] == "localhost"
    assert len(options["challenge"]) >= 43
