import secrets
import sys
from urllib.parse import urlparse, parse_qs
from lab.oauth import app, s256

app.config["REQUIRE_PKCE"] = "--require-pkce" in sys.argv
server = app.test_client()
use_pkce = "--pkce" in sys.argv

verifier = secrets.token_urlsafe(32)
params = {"client_id": "corkboard-mobile",
          "redirect_uri": "corkboard://callback"}
if use_pkce:
    params |= {"code_challenge": s256(verifier),
               "code_challenge_method": "S256"}
answer = server.get("/authorize", query_string=params)
if answer.status_code != 302:
    sys.exit(f"authorize refused: {answer.status_code}")
code = parse_qs(urlparse(answer.location).query)["code"][0]
print("the app receives a code; a malicious app on the phone sees it too")

stolen = server.post("/token", data={"code": code})
print("thief redeems the code alone ->", stolen.status_code, stolen.json)

if use_pkce:
    answer = server.get("/authorize", query_string=params)
    code = parse_qs(urlparse(answer.location).query)["code"][0]
    form = {"code": code, "code_verifier": verifier}
    real = server.post("/token", data=form)
    print("the real app sends its verifier ->", real.status_code, real.json)
