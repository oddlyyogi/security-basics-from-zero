import base64
import sys

payload = sys.argv[1].split(".")[0]
payload += "=" * (-len(payload) % 4)
print(base64.urlsafe_b64decode(payload).decode())
