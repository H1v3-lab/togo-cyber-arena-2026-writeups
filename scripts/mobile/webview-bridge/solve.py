#!/usr/bin/env python3
import base64, hashlib

ENC = "zaNKM9Bif94xgxM/RANJzlCmSSEwWsT1qCGcr9XIF0Y="
token = b"brg_2f9a_unlock_token"
ct = base64.b64decode(ENC)
out = bytearray(len(ct))
for i in range(len(ct)):
    md = hashlib.sha256()
    md.update(token)
    md.update(bytes([(i // 32) & 0xFF]))
    out[i] = ct[i] ^ md.digest()[i % 32]
print(out.decode())
