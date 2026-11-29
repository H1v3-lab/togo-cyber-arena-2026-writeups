# twin-palette — writeup

## Résumé
PNG indexé avec palette « jumelle » : chaque couleur RGB apparaît deux fois (indices `2k` / `2k+1`). Le LSB de l’index de chaque pixel encode le flag, invisible une fois rendu en RGB.

## Étapes
1. Parser `mosaic.png` (IHDR 96×64, color type 3, PLTE 256 entrées).
2. Constater que les indices 0–31 forment 16 paires de RGB identiques ; le reste est noir inutilisé.
3. Extraire `index & 1` pour chaque pixel (row-major).
4. Grouper 8 bits MSB-first → `NCTF{REDACTED}`.

## Flag
`NCTF{REDACTED}`

## Script
Voir `solve.py`.