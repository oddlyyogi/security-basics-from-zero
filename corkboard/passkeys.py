import json
from flask import Blueprint, request, session, abort
from webauthn import generate_registration_options, options_to_json
from webauthn import verify_registration_response
from webauthn import generate_authentication_options
from webauthn import verify_authentication_response
from webauthn.helpers import base64url_to_bytes
from webauthn.helpers.structs import AuthenticatorSelectionCriteria
from webauthn.helpers.structs import ResidentKeyRequirement

RP_ID = "localhost"
ORIGIN = "https://localhost:5443"
bp = Blueprint("passkeys", __name__)

def db():
    from corkboard.app import db as app_db
    return app_db()

@bp.post("/passkeys/register/options")
def register_options():
    uid = session.get("uid")
    if uid is None:
        abort(401)
    q = "SELECT name FROM users WHERE id = ?"
    name = db().execute(q, (uid,)).fetchone()["name"]
    options = generate_registration_options(
        rp_id=RP_ID, rp_name="Corkboard",
        user_id=str(uid).encode(), user_name=name,
        authenticator_selection=AuthenticatorSelectionCriteria(
            resident_key=ResidentKeyRequirement.REQUIRED))
    session["challenge"] = options.challenge
    return options_to_json(options)

@bp.post("/passkeys/register")
def register():
    uid = session.get("uid")
    if uid is None or "challenge" not in session:
        abort(401)
    result = verify_registration_response(
        credential=request.get_json(),
        expected_challenge=session.pop("challenge"),
        expected_origin=ORIGIN, expected_rp_id=RP_ID)
    q = "INSERT INTO passkeys VALUES (?, ?, ?, ?)"
    db().execute(q, (result.credential_id, uid,
                     result.credential_public_key, result.sign_count))
    db().commit()
    return {"ok": True}

@bp.post("/passkeys/login/options")
def login_options():
    options = generate_authentication_options(rp_id=RP_ID)
    session["challenge"] = options.challenge
    return options_to_json(options)

@bp.post("/passkeys/login")
def login():
    credential = request.get_json()
    if "challenge" not in session:
        abort(401)
    q = "SELECT * FROM passkeys WHERE id = ?"
    key_id = base64url_to_bytes(credential["id"])
    row = db().execute(q, (key_id,)).fetchone()
    if row is None:
        abort(401)
    result = verify_authentication_response(
        credential=credential,
        expected_challenge=session.pop("challenge"),
        expected_origin=ORIGIN, expected_rp_id=RP_ID,
        credential_public_key=row["public_key"],
        credential_current_sign_count=row["sign_count"])
    q = "UPDATE passkeys SET sign_count = ? WHERE id = ?"
    db().execute(q, (result.new_sign_count, key_id))
    db().commit()
    session.clear()
    session["uid"] = row["owner"]
    return {"ok": True, "user": row["owner"]}
