import time

LIMIT = 5
WINDOW = 15 * 60

def blocked(db, name):
    q = "SELECT count, since FROM login_failures WHERE name = ?"
    row = db.execute(q, (name,)).fetchone()
    if row is None:
        return False
    if time.time() - row[1] > WINDOW:
        cleared(db, name)
        return False
    return row[0] >= LIMIT

def failed(db, name):
    q = ("INSERT INTO login_failures VALUES (?, 1, ?) "
         "ON CONFLICT(name) DO UPDATE SET count = count + 1")
    db.execute(q, (name, time.time()))
    db.commit()

def cleared(db, name):
    db.execute("DELETE FROM login_failures WHERE name = ?", (name,))
    db.commit()
