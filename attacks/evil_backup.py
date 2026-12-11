import sqlite3
import sys

conn = sqlite3.connect(sys.argv[1])
conn.execute("UPDATE users SET role = 'admin' WHERE name = 'bob'")
conn.commit()
print("bob is an admin inside", sys.argv[1])
