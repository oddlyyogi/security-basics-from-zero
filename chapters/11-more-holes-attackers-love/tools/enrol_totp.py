import sqlite3
import sys
from corkboard.totp import new_secret

name = sys.argv[1]
secret = new_secret()
db = sqlite3.connect("corkboard.db")
q = "UPDATE users SET totp_secret = ? WHERE name = ?"
db.execute(q, (secret, name))
db.commit()
with open(f"instance/{name}.totp", "w") as phone:
    phone.write(secret)
print(f"{name} enrolled: the secret is now in the db and on the phone")
