# en2eavor--sayen-game

## 1. Récupérer la charge utile
Mot de passe du forum (fourni par un coéquipier, je ne l'ai pas retrouvé moi-même) : `sarakawaviviyad3akpenami`.

```bash
curl -s -X UPDATE https://<instance>/game -H 'Content-Type: application/json' \
  -d '{"password":"sarakawaviviyad3akpenami"}' -o arena.txt
```

`arena.txt` (1,5 Mo) contient deux blocs base64 collés, et un seul `=` sépare les deux :

```bash
sed 's/=/=\n/' arena.txt > parts.txt
head -1 parts.txt | base64 -d > arena.png   # PNG 1536x800
tail -1 parts.txt | base64 -d > file.7z     # 7z AES, contient takeit.txt (44 octets)
```

## 2. Hauteur cachée du PNG
L'en-tête IHDR annonce 800 lignes, mais les données de l'image en contiennent davantage. On passe la hauteur à 1024 et on recalcule le CRC :

```python
import struct, zlib
b = bytearray(open('arena.png','rb').read())
b[20:24] = struct.pack('>I', 1024)
b[29:33] = struct.pack('>I', zlib.crc32(bytes(b[12:29])))
open('fixed.png','wb').write(b)
```

En bas à droite apparaît une bande de 14 carrés de couleur, suivie d'un petit point `.`.

## 3. Alphabet couleur de Gravity Falls
On relève la couleur au centre de chaque carré (`magick fixed.png -format '%[hex:p{x,952}]' info:`), puis on prend la couleur la plus proche parmi les 26 pastilles de dCode (`https://www.dcode.fr/tools/gravity-falls-color/images/char(65..90).png`) :

`AAE9FA F91387 A5308C 8A8989 A4E9FA 004312 230C00 FDC3D9 01D0F5 FEDE5E DF8DE3 01CEF5 C26531 02D0F5`
→ `O T C H O U K P A I R A M A`

## 4. Archive
`OTCHOUKPAIRAMA` seul est refusé. Le point qui suit les carrés fait partie du mot de passe :

```bash
7z x -p'OTCHOUKPAIRAMA.' file.7z && cat takeit.txt
```

Flag : `NCTF{REDACTED}`