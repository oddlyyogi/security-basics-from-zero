import hashlib
import hmac

def sign(key, name):
    return hmac.new(key, name.encode(), hashlib.sha256).hexdigest()

def is_valid(key, name, signature):
    return hmac.compare_digest(sign(key, name), signature)
