import os
import tempfile

secret = tempfile.NamedTemporaryFile(delete=False)
secret.write(os.urandom(32))
secret.close()
os.environ.setdefault("CORKBOARD_SECRET_FILE", secret.name)
