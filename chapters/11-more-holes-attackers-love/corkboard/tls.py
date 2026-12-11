import ssl
import sys
from corkboard.app import app

def context(client_certs=False):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    ctx.load_cert_chain("pki/server.crt", "pki/server.key")
    if client_certs:
        ctx.verify_mode = ssl.CERT_REQUIRED
        ctx.load_verify_locations("pki/ca.crt")
    return ctx

if __name__ == "__main__":
    mtls = "--mtls" in sys.argv
    app.run(host="127.0.0.1", port=5443, ssl_context=context(mtls))
