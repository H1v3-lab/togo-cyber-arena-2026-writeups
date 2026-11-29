#!/usr/bin/env python3
"""Extract flag from twin-palette PNG (LSB of palette indices)."""
from PIL import Image
import re
import sys

def extract(path: str) -> str:
    img = Image.open(path)
    assert img.mode == "P"
    bits = [p & 1 for p in img.getdata()]
    out = bytearray()
    for i in range(0, len(bits) // 8 * 8, 8):
        b = 0
        for bit in bits[i : i + 8]:
            b = (b << 1) | bit
        out.append(b)
    m = re.search(rb"NCTF\{[^}]+\}", bytes(out))
    if not m:
        raise SystemExit("flag not found")
    return m.group().decode()

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "files/mosaic.png"
    print(extract(path))
