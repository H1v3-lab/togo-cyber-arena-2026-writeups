# firmware-blob (hardware / reverse) — CTF national / pré-qualification

> Dossier de travail local : `firmware-bin` (fichier `firmware.bin`).

**Résumé** : conteneur de firmware « maison » `FWB1` dont la section `.flag` est juste
XOR-ée (clé cyclique) avec la clé rangée en clair dans la section voisine `.key`.

## Analyse

Le challenge ne fournit qu'un fichier `firmware.bin` (141 octets, `file` → `data`).
Un `strings` révèle la structure : magic `FWB1`, trois noms de sections (`.boot`,
`.key`, `.flag`) et le texte lisible `bootloader v1.2 (c) acme embedded`.

En lisant les octets, on reconnaît un petit format conteneur :

- En-tête : magic `FWB1` (4 o) + version `02 01` + nombre de sections `03` + padding.
- Table de sections, 20 octets chacune : `nom[8]` · `offset u32-LE` · `taille u32-LE` · `type u32-LE`.

Parsing de la table :

| section | offset | taille | type | contenu |
|---|---|---|---|---|
| `.boot` | 0x44 | 0x22 | 0 | `bootloader v1.2 (c) acme embedded` (texte) |
| `.key`  | 0x66 | 0x04 | 0 | `5a 13 a7 6c` |
| `.flag` | 0x6a | 0x23 | 1 | données illisibles (35 octets) |

La section `.flag` est la seule avec `type=1` (les deux autres `type=0` = texte clair).
La clé de 4 octets est stockée juste à côté dans `.key`. Il suffit d'un XOR cyclique
de `.flag` avec cette clé.

## Exploitation

Script de parsing / déchiffrement (lecture seule, le fichier n'est jamais exécuté) :

```python
import struct

data = open("firmware.bin", "rb").read()
assert data[:4] == b"FWB1"
nsec = data[6]                      # octet "nombre de sections"
secs = {}
off = 8
for _ in range(nsec):
    name = data[off:off+8].rstrip(b"\x00").decode()
    o, size, typ = struct.unpack_from("<III", data, off+8)
    secs[name] = (o, size, typ)
    off += 20

key = data[secs[".key"][0]: secs[".key"][0] + secs[".key"][1]]   # 5a13a76c
fo, fsize, _ = secs[".flag"]
blob = data[fo: fo + fsize]
flag = bytes(b ^ key[i % len(key)] for i, b in enumerate(blob))
print(flag.decode())
```

Le XOR cyclique de `.flag` (35 octets) avec la clé `5a 13 a7 6c` donne directement le flag.

## Flag

`NCTF{REDACTED}` (flag réel obtenu lors du solve, masqué ici).
