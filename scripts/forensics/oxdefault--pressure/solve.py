#!/usr/bin/env python3
# Décodage tablette graphique USB -> tracé du flag manuscrit
# Usage: tshark -r capture.pcap -Y "usb.transfer_type==0x01" -T fields -e usb.capdata > hid.txt ; python3 solve.py
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

rows = [l.strip() for l in open('hid.txt') if l.strip()]
b = [bytes.fromhex(r) for r in rows]

# byte0=1 -> stylet en contact ; bytes1-2 LE = X ; bytes3-4 LE = Y ; bytes5-6 LE = pression
pts = [(int.from_bytes(x[1:3], 'little'), int.from_bytes(x[3:5], 'little'))
       for x in b if x[0] == 1]
xs = [p[0] for p in pts]
ys = [p[1] for p in pts]

fig, ax = plt.subplots(figsize=(40, 6))
ax.scatter(xs, ys, s=1)
ax.invert_yaxis()           # origine tablette en haut
ax.set_aspect('equal')
fig.savefig('flag.png', dpi=80, bbox_inches='tight')
# Lecture visuelle : NCTF{REDACTED}
print("points:", len(pts), "-> voir flag.png")
