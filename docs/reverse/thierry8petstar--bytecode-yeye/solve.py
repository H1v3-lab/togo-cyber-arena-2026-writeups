MASK = [244, 215, 42, 13, 96, 67, 166, 185, 156, 255, 210, 53, 8, 107, 78, 161, 132, 231, 250, 221, 48, 19, 118, 73, 172, 143, 226]
ROT  = [1, 4, 7, 2, 5, 0, 3, 6, 1, 4, 7, 2, 5, 0, 3, 6, 1, 4, 7, 2, 5, 0, 3, 6, 1, 4, 7]
TARGET = bytes.fromhex("75493f2d6321fe73f3c9de45ad3439b4b798caa6ed7eb88b8bcecf")
out=b""
for t,m,r in zip(TARGET,MASK,ROT):
    x=((t>>r)|(t<<(8-r)))&0xff if r else t
    out+=bytes([x^m])
print(out)
