# mem-struct

1. `strings` fait apparaître `NCTF{REDACTED}` à 0x11ff : c'est le leurre annoncé par l'énoncé.
2. J'ai parcouru le dump pour trouver une structure de 16 octets dont deux champs sont petits : un offset inférieur à 0x10000 et une longueur. Un seul candidat apparaît, à **0x74c0** : `ede7f50f 1d3c6b5a 40b80000 21000000`, lu en `<IIII` comme (magic=0x0ff5e7ed, key=0x5a6b3c1d, offset=0xb840, len=0x21).
3. Les 33 octets à 0xb840, XOR avec la clé de 4 octets `1d 3c 6b 5a` appliquée en boucle, donnent `NCTF{REDACTED}`.