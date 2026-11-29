#!/usr/bin/env python3
import base64, struct

ct = base64.b64decode(open("files/output.txt").read().strip())
s = struct.unpack("<I", bytes(c ^ p for c, p in zip(ct[:4], b"NCTF")))[0]

def xorshift32(x):
    x ^= (x << 13) & 0xffffffff
    x ^= (x >> 17) & 0xffffffff
    x ^= (x << 5) & 0xffffffff
    return x & 0xffffffff

ks = bytearray(struct.pack("<I", s))
st = s
while len(ks) < len(ct):
    st = xorshift32(st)
    ks += struct.pack("<I", st)

print(bytes(c ^ k for c, k in zip(ct, ks)).decode())
