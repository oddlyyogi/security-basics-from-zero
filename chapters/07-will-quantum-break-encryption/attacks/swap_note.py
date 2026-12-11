import sqlite3

db = sqlite3.connect("corkboard.db")
q = "SELECT body FROM notes WHERE owner = 3 AND private = 1"
stolen = db.execute(q).fetchone()[0]
q = "INSERT INTO notes (owner, body, private) VALUES (2, ?, 1)"
db.execute(q, (stolen,))
db.commit()
print("copied carol's sealed note into a private note owned by bob")
