#!/usr/bin/env python3
ct = bytes.fromhex("4202c5143f881693a32053e17e8857fda32d075db216993ea87d5461")
C  = bytes.fromhex("c521fb35")          # magic aabbccdd -> cle XOR (layer1)
D  = bytes.fromhex("99beadce3548d1df")  # magic 11223344 -> cle ADD (layer2)
swapnib = lambda d: bytes(((x << 4) | (x >> 4)) & 0xff for x in d)
sub = lambda d, k: bytes((b - k[i % len(k)]) & 0xff for i, b in enumerate(d))
add = lambda d, k: bytes((b + k[i % len(k)]) & 0xff for i, b in enumerate(d))
xor = lambda d, k: bytes(b ^ k[i % len(k)] for i, b in enumerate(d))
pt = xor(sub(swapnib(ct), D), C)
print(pt.decode())
assert swapnib(add(xor(pt, C), D)) == ct
