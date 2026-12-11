import shutil
import sys
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

PRIVATE = "keys/backup_private.pem"
PUBLIC = "keys/backup_public.pem"
PSS = padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                  salt_length=padding.PSS.DIGEST_LENGTH)

def load_private():
    with open(PRIVATE, "rb") as f:
        return serialization.load_pem_private_key(f.read(), password=None)

def load_public():
    with open(PUBLIC, "rb") as f:
        return serialization.load_pem_public_key(f.read())

def create(db, out):
    shutil.copyfile(db, out)
    data = open(out, "rb").read()
    signature = load_private().sign(data, PSS, hashes.SHA256())
    open(out + ".sig", "wb").write(signature)

def restore(backup, db):
    data = open(backup, "rb").read()
    signature = open(backup + ".sig", "rb").read()
    try:
        load_public().verify(signature, data, PSS, hashes.SHA256())
    except InvalidSignature:
        sys.exit("signature check failed: refusing to restore")
    shutil.copyfile(backup, db)

if __name__ == "__main__":
    action, src, dst = sys.argv[1:4]
    create(src, dst) if action == "create" else restore(src, dst)
    print(action, "done:", dst)
