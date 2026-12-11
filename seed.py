import sqlite3

conn = sqlite3.connect("corkboard.db")
conn.executescript(open("corkboard/schema.sql").read())
users = [("alice", "sunshine1", "admin"),
         ("bob", "letmein", "member"),
         ("carol", "Tr0ub4dor&3", "member")]
q = "INSERT INTO users (name, password, role) VALUES (?, ?, ?)"
conn.executemany(q, users)
notes = [(1, "Release train leaves Friday at 4pm", 0),
         (2, "Coffee machine on floor 2 is fixed", 0),
         (3, "My locker code is 4417", 1)]
q = "INSERT INTO notes (owner, body, private) VALUES (?, ?, ?)"
conn.executemany(q, notes)
conn.commit()
print("seeded", len(users), "users and", len(notes), "notes")
