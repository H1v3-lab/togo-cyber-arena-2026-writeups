# png-text-chunk (stego / forensics) — CTF national / pré-qualification

> Dossier de travail local : `badge-png` (fichier `badge.png`).

**Résumé** : Le flag est éclaté dans dix chunks PNG ancillaires `tEXt` (clés `frg00`..`frg09`,
5 octets chacun) ; on concatène leurs valeurs dans l'ordre puis on décode en Base85.

## Analyse

`badge.png` est un petit PNG valide. L'astuce n'est ni dans les pixels ni dans des données
appendées après `IEND` : entre `IHDR`/`IDAT` et `IEND` on trouve **dix chunks ancillaires
`tEXt`** dont les mots-clés vont de `frg00` à `frg09` (« fragments »). Chaque valeur fait
5 octets et ressemble à de l'ASCII Base85 (`PD4~i`, `dtq*4`, …).

Un dump des chunks (`pngcheck -v`, ou un parseur maison) révèle les clés `frgNN`, ce qui
suggère un réassemblage ordonné.

## Exploitation

Parcourir les chunks, récupérer les `tEXt frg00`..`frg09`, concaténer les valeurs dans
l'ordre des indices, puis `base64.b85decode`.

Script de solve (lecture seule ; `badge.png` est une donnée non fiable → le script est hors
de son dossier et reçoit le chemin en argument, lancé avec `python3 -I`) :

```python
import struct, base64, sys

data = open(sys.argv[1], "rb").read()
assert data[:8] == b"\x89PNG\r\n\x1a\n"

texts, i = {}, 8
while i < len(data):
    ln = struct.unpack(">I", data[i:i + 4])[0]
    typ = data[i + 4:i + 8]
    body = data[i + 8:i + 8 + ln]
    if typ == b"tEXt":
        k, _, v = body.partition(b"\x00")
        texts[k.decode()] = v
    i += 12 + ln  # longueur + type(4) + données + CRC(4)

blob = b"".join(texts[f"frg{n:02d}"] for n in range(10))
print(base64.b85decode(blob).decode())
```

Les 50 octets concaténés décodent en Base85 vers le flag (thème : les chunks PNG ancillaires
transportent des secrets).

## Flag

`NCTF{REDACTED}` (flag réel obtenu lors du solve, masqué ici).
