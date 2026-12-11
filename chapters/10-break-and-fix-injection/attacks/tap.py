import re
import socket
import sys
import threading

LISTEN, TARGET = int(sys.argv[1]), int(sys.argv[2])

def readable(data):
    text = "".join(chr(b) if 32 <= b < 127 else "." for b in data)
    return re.sub(r"\.{3,}", "..", text)[-110:]

def pipe(src, dst, show):
    try:
        while data := src.recv(4096):
            if show:
                print(f"{len(data):4} bytes: {readable(data)}", flush=True)
            dst.sendall(data)
    except OSError:
        pass
    src.close()
    dst.close()

server = socket.create_server(("127.0.0.1", LISTEN))
while True:
    client, _ = server.accept()
    upstream = socket.create_connection(("127.0.0.1", TARGET))
    threading.Thread(target=pipe, args=(client, upstream, True)).start()
    threading.Thread(target=pipe, args=(upstream, client, False)).start()
