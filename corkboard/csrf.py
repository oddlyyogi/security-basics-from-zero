import hmac
import secrets
from flask import session, request, abort
from corkboard import audit

def token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]

def check():
    site = request.headers.get("Sec-Fetch-Site", "same-origin")
    if site not in ("same-origin", "none"):
        audit.event("csrf_blocked", site=site, path=request.path,
                    ip=request.remote_addr)
        abort(403)
    sent = request.form.get("csrf", "")
    expected = session.get("csrf", "")
    if not expected or not hmac.compare_digest(sent, expected):
        abort(403)
