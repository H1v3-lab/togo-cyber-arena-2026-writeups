# boazak-atike (crypto) — CTF national / pré-qualification

**Résumé** : padding oracle sur AES-CBC (attaque de Vaudenay) — le service expose un
endpoint qui révèle si le padding PKCS#7 d'un chiffré est valide, ce qui permet de
déchiffrer le message octet par octet sans la clé.

## Analyse
Le challenge fournit un chiffré AES-CBC (IV + 2 blocs) et une instance distante avec un
endpoint `/oracle?data=<hex>` : une réponse « valid » (ou un statut 200 / une réponse
rapide) signale un padding PKCS#7 correct, une réponse « invalid » (ou un timeout / statut
400) un padding incorrect. Ce distingueur est l'oracle de padding classique.

Chiffré ciblé (`TARGET`), découpé en blocs de 16 octets :
```
bad003b8909ee384529987891c35e4f9 b9f905bc8f01ea813d56f3da429afb46 7c556d714c5c57c13f31719b8fb4667d
         (IV = blocs[0])                (C1 = blocs[1])                (C2 = blocs[2])
```

## Exploitation
Pour chaque bloc cible `Ci`, on forge le bloc précédent octet par octet. En jouant sur
l'octet `C'[j]` et en observant quand le padding devient valide, on obtient l'octet
intermédiaire `I[j] = C'[j] ^ pad`, puis le clair `P[j] = I[j] ^ Cprev[j]`.

Script de solve retrouvé (`solve.py`, instance en placeholder) :

```python
#!/usr/bin/env python3
"""Padding oracle (Vaudenay) sur AES-CBC pour boazak--atike."""
import requests, sys

HOST = "https://<instance>.t.ctf.tg"      # placeholder
BLOCK_SIZE = 16
TARGET = "bad003b8909ee384529987891c35e4f9b9f905bc8f01ea813d56f3da429afb467c556d714c5c57c13f31719b8fb4667d"

ct = bytes.fromhex(TARGET)
blocks = [ct[i:i+BLOCK_SIZE] for i in range(0, len(ct), BLOCK_SIZE)]

def oracle(data_hex):
    try:
        r = requests.get(f"{HOST}/oracle", params={"data": data_hex}, timeout=3)
        return "valid" in r.text.lower()
    except Exception:
        return False

plaintext = b""
for bi in range(1, len(blocks)):             # on saute l'IV
    prev, curr = bytearray(blocks[bi-1]), blocks[bi]
    inter = [0]*BLOCK_SIZE
    dec   = [0]*BLOCK_SIZE
    for pos in range(BLOCK_SIZE-1, -1, -1):
        pad = BLOCK_SIZE - pos
        crafted = bytearray(BLOCK_SIZE) + curr
        for k in range(pos+1, BLOCK_SIZE):
            crafted[k] = inter[k] ^ pad
        for g in range(256):
            crafted[pos] = g
            if oracle(crafted.hex()):
                inter[pos] = g ^ pad
                dec[pos]   = inter[pos] ^ prev[pos]
                break
        else:
            sys.exit("byte not found")
    plaintext += bytes(dec)

pad_len = plaintext[-1]                       # retrait du padding PKCS#7
if 1 <= pad_len <= BLOCK_SIZE:
    plaintext = plaintext[:-pad_len]
print(plaintext.decode(errors="replace"))
```

Plusieurs variantes ont été essayées pour contourner le rate-limiting / bannissement de
l'instance : requêtes asynchrones par lots (`solve2.py`), version séquentielle à timeout
court (`solve3.py`), ajout d'un User-Agent navigateur (`solve4.py`), et distingueur basé
sur le code HTTP 200/400 plutôt que le corps (`solve5.py`). La logique Vaudenay est
identique dans toutes.

Le clair déchiffré est `permission:admin@corp.io` (une fois le padding PKCS#7 retiré) ;
le flag a été obtenu à partir de ce clair / de la réponse de l'instance.

## Flag
`NCTF{REDACTED}` (flag réel obtenu lors du solve, masqué ici).
