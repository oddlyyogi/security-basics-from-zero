import sqlite3
from corkboard.passwords import hash_password
from corkboard.crypto import load_key, seal

conn = sqlite3.connect("corkboard.db")
conn.executescript(open("corkboard/schema.sql").read())
users = [("alice", hash_password("sunshine1"), "admin"),
         ("bob", hash_password("letmein"), "member"),
         ("carol", hash_password("Tr0ub4dor&3"), "member"),
         ("dave", hash_password("letmein"), "member")]
q = "INSERT INTO users (name, password_hash, role) VALUES (?, ?, ?)"
conn.executemany(q, users)
notes = [(1, "Release train leaves Friday at 4pm", 0),
         (2, "Coffee machine on floor 2 is fixed", 0),
         (3, seal(load_key(), 3, "My locker code is 4417"), 1)]
q = "INSERT INTO notes (owner, body, private) VALUES (?, ?, ?)"
conn.executemany(q, notes)
conn.commit()
print("seeded", len(users), "users and", len(notes), "notes")
