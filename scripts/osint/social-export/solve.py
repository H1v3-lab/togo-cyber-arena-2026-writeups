#!/usr/bin/env python3
ct = bytes.fromhex(
    "3d2b35221404120e1736070812010d3b0b1e15052d01030b1704043b1718013c0200140a0715"
)
key = b"shadowscribe"
print(bytes(c ^ key[i % len(key)] for i, c in enumerate(ct)).decode())
