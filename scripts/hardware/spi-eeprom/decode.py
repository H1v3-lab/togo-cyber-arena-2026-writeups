import csv, sys
rows = list(csv.DictReader(open(sys.argv[1])))
cur = None; frames = []; prev_clk = 0
for r in rows:
    cs, clk = int(r['CS']), int(r['CLK'])
    mosi, miso = int(r['MOSI']), int(r['MISO'])
    if cs == 0 and cur is None:
        cur = {'mosi': [], 'miso': []}
    if cs == 1 and cur is not None:
        frames.append(cur); cur = None
    if cur is not None and clk == 1 and prev_clk == 0:
        cur['mosi'].append(mosi); cur['miso'].append(miso)
    prev_clk = clk
def tobytes(bits):
    out = []
    for i in range(0, len(bits) - len(bits) % 8, 8):
        v = 0
        for b in bits[i:i+8]: v = (v << 1) | b
        out.append(v)
    return bytes(out)
for f in frames:
    print(tobytes(f['miso']))
