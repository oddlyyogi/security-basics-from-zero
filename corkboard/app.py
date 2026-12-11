import sqlite3
from flask import Flask, g, request, session
from flask import redirect, render_template, abort

app = Flask(__name__)
app.secret_key = "dev"
DB = "corkboard.db"

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(error):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()

def current_user():
    uid = session.get("uid")
    if uid is None:
        return None
    q = "SELECT * FROM users WHERE id = ?"
    return db().execute(q, (uid,)).fetchone()

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    name = request.form["name"]
    password = request.form["password"]
    q = "SELECT * FROM users WHERE name = ?"
    user = db().execute(q, (name,)).fetchone()
    if user is None or user["password"] != password:
        error = "Wrong name or password"
        return render_template("login.html", error=error), 401
    session["uid"] = user["id"]
    return redirect("/")

@app.get("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.get("/")
def board():
    user = current_user()
    if user is None:
        return redirect("/login")
    notes = db().execute(
        "SELECT notes.*, users.name AS author FROM notes"
        " JOIN users ON users.id = notes.owner"
        " WHERE private = 0 OR owner = ? ORDER BY notes.id DESC",
        (user["id"],)).fetchall()
    return render_template("board.html", user=user, notes=notes)

@app.post("/notes")
def add_note():
    user = current_user()
    if user is None:
        abort(401)
    private = 1 if request.form.get("private") else 0
    q = "INSERT INTO notes (owner, body, private) VALUES (?, ?, ?)"
    db().execute(q, (user["id"], request.form["body"], private))
    db().commit()
    return redirect("/")

@app.get("/admin")
def admin():
    user = current_user()
    if user is None:
        return redirect("/login")
    if user["role"] != "admin":
        abort(403)
    q = "SELECT id, name, role FROM users"
    users = db().execute(q).fetchall()
    return render_template("admin.html", user=user, users=users)
