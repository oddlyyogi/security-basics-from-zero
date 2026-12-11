from flask import Flask
from flask.sessions import SecureCookieSessionInterface

app = Flask("forger")
app.secret_key = "dev"
signer = SecureCookieSessionInterface().get_signing_serializer(app)
print(signer.dumps({"uid": 1}))
