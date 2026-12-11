from functools import wraps
import jwt
from flask import Blueprint, request, g, abort
from corkboard import tokens
from corkboard.crypto import load_key, unseal
from corkboard.passwords import check_password, DUMMY

bp = Blueprint("api", __name__, url_prefix="/api")

def db():
    from corkboard.app import db as app_db
    return app_db()

def require_token(role=None):
    def wrap(view):
        @wraps(view)
        def inner(*args, **kwargs):
            header = request.headers.get("Authorization", "")
            if not header.startswith("Bearer "):
                abort(401)
            try:
                g.claims = tokens.check(header.removeprefix("Bearer "))
            except jwt.InvalidTokenError:
                abort(401)
            if role and g.claims["role"] != role:
                abort(403)
            return view(*args, **kwargs)
        return inner
    return wrap

@bp.post("/token")
def token():
    name = request.form.get("name", "")
    q = "SELECT * FROM users WHERE name = ?"
    user = db().execute(q, (name,)).fetchone()
    stored = user["password_hash"] if user else DUMMY
    ok = check_password(stored, request.form.get("password", ""))
    if not ok or user is None or user["totp_secret"]:
        abort(401)
    return {"token": tokens.issue(user)}

def can_read(claims, note):
    return not note["private"] or str(note["owner"]) == claims["sub"]

@bp.get("/notes/<int:note_id>")
@require_token()
def read_note(note_id):
    q = "SELECT * FROM notes WHERE id = ?"
    note = db().execute(q, (note_id,)).fetchone()
    if note is None or not can_read(g.claims, note):
        abort(404)
    body = note["body"]
    if note["private"]:
        body = unseal(load_key(), note["owner"], body)
    return {"id": note["id"], "owner": note["owner"], "body": body}

@bp.get("/users")
@require_token(role="admin")
def users():
    rows = db().execute("SELECT id, name, role FROM users").fetchall()
    return {"users": [dict(r) for r in rows]}
