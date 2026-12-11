import os
import time
import jwt

KEY_FILE = os.environ.get("CORKBOARD_JWT_KEY_FILE", "instance/jwt_key")
AUDIENCE, ISSUER = "corkboard-api", "corkboard"

def key():
    with open(KEY_FILE, "rb") as f:
        return f.read()

def issue(user):
    now = int(time.time())
    claims = {"sub": str(user["id"]), "role": user["role"],
              "iss": ISSUER, "aud": AUDIENCE, "iat": now, "exp": now + 900}
    return jwt.encode(claims, key(), algorithm="HS256")

def check(token):
    return jwt.decode(token, key(), algorithms=["HS256"],
                      audience=AUDIENCE, issuer=ISSUER,
                      options={"require": ["exp", "sub", "aud", "iss"]})
