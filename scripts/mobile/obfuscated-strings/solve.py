DATA = [7, 144, 142, 64, 246, 148, 36, 240, 67, 51, 220, 171, 16, 136, 28, 154, 238, 240, 155, 120, 173, 129, 165, 40, 70, 96, 9, 93, 150, 122, 175, 148, 166]
out = bytearray(len(DATA))
for i, d in enumerate(DATA):
    x = d ^ 0xA5
    r = (i % 5) + 1
    x = ((x >> r) | (x << (8 - r))) & 0xFF
    x = (x - (i * 7 + 3)) & 0xFF
    out[i] = x
print(out.decode())
