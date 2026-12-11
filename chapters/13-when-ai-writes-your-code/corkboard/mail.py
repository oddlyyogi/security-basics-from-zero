import os

def api_key():
    return os.environ["CORKBOARD_MAIL_KEY"]

def send(to, text):
    if not api_key():
        raise RuntimeError("CORKBOARD_MAIL_KEY is empty")
    return {"to": to, "characters": len(text)}
