#!/usr/bin/env python3
# sqlite-union — extraction du flag depuis shop.db
# cipher/xkey lus dans la table `secrets`
c = bytes.fromhex("25263a321e581d061a183a1d0c1e16081131000d482c071c12010b072d120f08071a3a5e160c071311311b1d0416")
k = b"kente-souvenirs"
print(bytes(b ^ k[i % len(k)] for i, b in enumerate(c)).decode())
