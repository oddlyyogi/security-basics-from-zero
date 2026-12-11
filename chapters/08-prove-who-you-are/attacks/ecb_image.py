import os
import struct
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

W, H = 480, 320

def color(x, y):
    if (x - 330) ** 2 + (y - 90) ** 2 < 40 ** 2:
        return (40, 40, 200, 255)
    if 60 <= x < 360 and 70 <= y < 270:
        if 100 <= x < 320 and (y - 120) % 40 < 14 and y < 250:
            return (60, 60, 60, 255)
        return (120, 240, 255, 255)
    return (80, 130, 185, 255)

def save(name, pixels):
    header = struct.pack("<2sIHHI", b"BM", 54 + len(pixels), 0, 0, 54)
    info = struct.pack("<IiiHHIIiiII", 40, W, H, 1, 32, 0,
                       len(pixels), 2835, 2835, 0, 0)
    with open(f"pics/{name}", "wb") as f:
        f.write(header + info + pixels)

rows = [bytes(c for x in range(W) for c in color(x, y))
        for y in reversed(range(H))]
pixels = b"".join(rows)
save("logo.bmp", pixels)

key = os.urandom(16)
ecb = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
save("ecb.bmp", ecb.update(pixels) + ecb.finalize())
cbc = Cipher(algorithms.AES(key), modes.CBC(os.urandom(16))).encryptor()
save("cbc.bmp", cbc.update(pixels) + cbc.finalize())
print("wrote pics/logo.bmp, pics/ecb.bmp and pics/cbc.bmp")
