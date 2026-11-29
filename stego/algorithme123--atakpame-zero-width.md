## Atakpamé zero-width (stego)

1. `annexe-caracteres.txt` : U+200B (ZWSP) → bit 0 ; le second séparateur « voisin de ZWSP » → U+200C (ZWNJ) → bit 1. Lecture dans `#annonce` uniquement, MSB first, octets ASCII.
2. `cat -v communique-agbonou.html` montre entre les mots de `#annonce` des séquences `e2 80 8b` (U+200B) et `e2 80 8c` (U+200C).
3. Extraction : 240 bits → 30 octets → **`NCTF{REDACTED}`**.

Leurre : commentaire HTML `NCTF{REDACTED}` (« brouillon communication, ignore »).