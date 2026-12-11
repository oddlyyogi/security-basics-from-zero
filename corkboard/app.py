import ipaddress
import os
import sqlite3
import subprocess
from flask import Flask, g, request, session
from flask import redirect, render_template, abort
from corkboard.passwords import check_password, hash_password
from corkboard.passwords import needs_rehash, DUMMY
from corkboard.crypto import load_key, seal, unseal
from corkboard import throttle, totp
from corkboard.passkeys import bp as passkeys
from corkboard.api import bp as api
from corkboard import csrf
from corkboard.preview import title_of
from corkboard.transfer import load_notes
from corkboard import assistant
from corkboard import audit

app = Flask(__name__)
SECRET_FILE = os.environ.get("CORKBOARD_SECRET_FILE", "instance/secret_key")
app.secret_key = open(SECRET_FILE, "rb").read()
app.config.update(SESSION_COOKIE_NAME="__Host-session",
                  SESSION_COOKIE_SECURE=True,
                  SESSION_COOKIE_HTTPONLY=True,
                  SESSION_COOKIE_SAMESITE="Lax",
                  MAX_CONTENT_LENGTH=1_000_000)
app.register_blueprint(passkeys)
app.register_blueprint(api)
app.jinja_env.globals["csrf_token"] = csrf.token
DB = "corkboard.db"

@app.after_request
def strict_transport(response):
    if request.is_secure:
        hsts = "max-age=31536000; includeSubDomains"
        response.headers["Strict-Transport-Security"] = hsts
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; object-src 'none'; base-uri 'none'; "
        "frame-ancestors 'none'")
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response

@app.errorhandler(500)
def server_error(error):
    return "Something went wrong. It has been logged.", 500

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
    ip = request.remote_addr
    if throttle.blocked(db(), name):
        audit.event("login_throttled", name=name, ip=ip)
        error = "Too many attempts. Try again in 15 minutes."
        return render_template("login.html", error=error), 429
    q = "SELECT * FROM users WHERE name = ?"
    user = db().execute(q, (name,)).fetchone()
    stored = user["password_hash"] if user else DUMMY
    ok = check_password(stored, password) and user is not None
    if ok and user["totp_secret"]:
        ok = totp.verify(user["totp_secret"], request.form.get("code", ""))
    if not ok:
        audit.event("login_failure", name=name, ip=ip)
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
    audit.event("login_success", name=name, ip=ip)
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
    csrf.check()
    private = 1 if request.form.get("private") else 0
    body = request.form["body"]
    if len(body) > 2000:
        abort(413)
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
        audit.event("access_denied", name=user["name"], path="/admin",
                    ip=request.remote_addr)
        abort(403)
    q = "SELECT id, name, role FROM users"
    users = db().execute(q).fetchall()
    return render_template("admin.html", user=user, users=users)

@app.post("/notes/<int:note_id>/delete")
def delete_note(note_id):
    user = current_user()
    if user is None:
        abort(401)
    csrf.check()
    q = "DELETE FROM notes WHERE id = ? AND owner = ?"
    db().execute(q, (note_id, user["id"]))
    db().commit()
    return redirect("/")

@app.get("/search")
def search():
    user = current_user()
    if user is None:
        return redirect("/login")
    words = request.args.get("q", "")
    q = ("SELECT notes.body, users.name AS author FROM notes"
         " JOIN users ON users.id = notes.owner"
         " WHERE private = 0 AND body LIKE ?")
    rows = db().execute(q, (f"%{words}%",)).fetchall()
    return render_template("search.html", user=user, rows=rows, words=words)

@app.post("/admin/ping")
def ping():
    user = current_user()
    if user is None or user["role"] != "admin":
        abort(403)
    csrf.check()
    try:
        host = ipaddress.ip_address(request.form.get("host", ""))
    except ValueError:
        abort(400)
    command = ["ping", "-c", "1", str(host)]
    result = subprocess.run(command, capture_output=True, text=True,
                            timeout=5)
    return render_template("ping.html", user=user, output=result.stdout)

@app.post("/preview")
def preview():
    if current_user() is None:
        abort(401)
    csrf.check()
    try:
        return {"title": title_of(request.form.get("url", ""))}
    except (ValueError, OSError) as problem:
        return {"error": str(problem)}, 400

@app.post("/notes/import")
def import_notes():
    user = current_user()
    if user is None:
        abort(401)
    csrf.check()
    try:
        bodies = load_notes(request.files["file"].read())
    except (ValueError, KeyError):
        abort(400)
    q = "INSERT INTO notes (owner, body, private) VALUES (?, ?, 0)"
    db().executemany(q, [(user["id"], body) for body in bodies])
    db().commit()
    return {"imported": len(bodies)}

@app.get("/summary")
def summary():
    user = current_user()
    if user is None:
        return redirect("/login")
    q = ("SELECT notes.body, users.name AS author FROM notes"
         " JOIN users ON users.id = notes.owner WHERE private = 0")
    notes = db().execute(q).fetchall()
    text = assistant.summarise(notes)
    return render_template("summary.html", user=user, text=text)
