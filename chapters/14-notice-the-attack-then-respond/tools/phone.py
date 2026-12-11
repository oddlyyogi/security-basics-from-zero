import sys
from corkboard.totp import code

secret = open(sys.argv[1]).read().strip()
print(code(secret))
