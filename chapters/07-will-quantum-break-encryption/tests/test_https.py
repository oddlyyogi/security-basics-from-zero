from corkboard import app as cork

def test_hsts_only_over_https():
    client = cork.app.test_client()
    secure = client.get("/login", base_url="https://localhost")
    plain = client.get("/login", base_url="http://localhost")
    assert secure.headers["Strict-Transport-Security"].startswith(
        "max-age=31536000")
    assert "Strict-Transport-Security" not in plain.headers
