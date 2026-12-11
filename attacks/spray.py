import http.client
import ssl
import urllib.parse

tls = ssl.create_default_context(cafile="pki/ca.crt")
for name in ("alice", "bob", "carol", "dave", "erin"):
    conn = http.client.HTTPSConnection("localhost", 5443, context=tls)
    form = urllib.parse.urlencode({"name": name, "password": "Winter2026!"})
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    conn.request("POST", "/login", form, headers)
    print(name, conn.getresponse().status)
