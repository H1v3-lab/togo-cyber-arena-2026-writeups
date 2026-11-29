#!/usr/bin/env python3
import base64, hashlib

key = b"prod-ch_88f2a"
ct = base64.b64decode("4OVVlyypa9lFs0+tJQx8dlLJ43CW+JIIPetFsiX2KtA=")
out = bytearray(len(ct))
for i in range(len(ct)):
    md = hashlib.sha256()
    md.update(key)
    md.update(bytes([i // 32]))
    out[i] = ct[i] ^ md.digest()[i % 32]
print(bytes(out).decode())
