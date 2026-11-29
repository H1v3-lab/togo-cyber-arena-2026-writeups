#!/usr/bin/env python3
import base64, hashlib

canonical = "vaultapp://unlock/grant?code=s3cr3t-grant-0x5f"
ct = base64.b64decode("3KhNeZuFN8XgS34Zn4J+FNPdyrkDt8/b4kkmsiVsIg==")
out = bytearray()
for i in range(len(ct)):
    h = hashlib.sha256()
    h.update(canonical.encode())
    h.update(bytes([i // 32]))
    out.append(ct[i] ^ h.digest()[i % 32])
print(out.decode())
