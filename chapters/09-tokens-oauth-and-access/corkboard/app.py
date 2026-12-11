import os
import sqlite3
from flask import Flask, g, request, session
from flask import redirect, render_template, abort
from corkboard.passwords import check_password, hash_password
from corkboard.passwords import needs_rehash, DUMMY
from corkboard.crypto import load_key, seal, unseal
from corkboard import throttle, totp
from corkboard.passkeys import bp as passkeys
from corkboard.api import bp as api

app = Flask(__name__)
SECRET_FILE = os.environ.get("CORKBOARD_SECRET_FILE", "instance/secret_key")
app.secret_key = open(SECRET_FILE, "rb").read()
app.config.update(SESSION_COOKIE_NAME="__Host-session",
                  SESSION_COOKIE_SECURE=True,
                  SESSION_COOKIE_HTTPONLY=True,
                  SESSION_COOKIE_SAMESITE="Lax")
app.register_blueprint(passkeys)
app.register_blueprint(api)
DB = "corkboard.db"

@app.after_request
def strict_transport(response):
    if request.is_secure:
        hsts = "max-age=31536000; includeSubDomains"
        response.headers["Strict-Transport-Security"] = hsts
    return response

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
    if throttle.blocked(db(), name):
        error = "Too many attempts. Try again in 15 minutes."
        return render_template("login.html", error=error), 429
    q = "SELECT * FROM users WHERE name = ?"
    user = db().execute(q, (name,)).fetchone()
    stored = user["password_hash"] if user else DUMMY
    ok = check_password(stored, password) and user is not None
    if ok and user["totp_secret"]:
        ok = totp.verify(user["totp_secret"], request.form.get("code", ""))
    if not ok:
        throttle.failed(db(), name)
        error = "Wrong name, password or code"
        return render_template("login.html", error=error), 401
    throttle.cleared(db(), name)
    if needs_rehash(stored):
        q = "UPDATE users SET password_hash = ? WHERE id = ?"
        db().execute(q, (hash_password(password), user["id"]))
        db().commit()
    session.clear()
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
    notes = [dict(n) for n in notes]
    for note in notes:
        if note["private"]:
            text = unseal(load_key(), note["owner"], note["body"])
            note["body"] = text or "[this note could not be decrypted]"
    return render_template("board.html", user=user, notes=notes)

@app.post("/notes")
def add_note():
    user = current_user()
    if user is None:
        abort(401)
    private = 1 if request.form.get("private") else 0
    body = request.form["body"]
    if private:
        body = seal(load_key(), user["id"], body)
    q = "INSERT INTO notes (owner, body, private) VALUES (?, ?, ?)"
    db().execute(q, (user["id"], body, private))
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
