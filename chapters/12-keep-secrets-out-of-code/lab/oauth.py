import base64
import hashlib
import secrets
from flask import Flask, request, redirect, abort

app = Flask(__name__)
codes = {}

def s256(verifier):
    digest = hashlib.sha256(verifier.encode()).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode()

@app.get("/authorize")
def authorize():
    challenge = request.args.get("code_challenge")
    if app.config.get("REQUIRE_PKCE") and not challenge:
        abort(400, "code_challenge is required")
    code = secrets.token_urlsafe(16)
    codes[code] = challenge
    return redirect(f"{request.args['redirect_uri']}?code={code}")

@app.post("/token")
def token():
    code = request.form.get("code", "")
    if code not in codes:
        return {"error": "invalid_grant"}, 400
    challenge = codes.pop(code)
    verifier = request.form.get("code_verifier", "")
    if challenge and s256(verifier) != challenge:
        return {"error": "invalid_grant"}, 400
    return {"access_token": "token-for-" + code[:4], "token_type": "Bearer"}
