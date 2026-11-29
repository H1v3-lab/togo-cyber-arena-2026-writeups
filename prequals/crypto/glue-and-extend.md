## glue-and-extend — RSA Håstad broadcast

**Catégorie :** crypto (RSA)

**Fichier :** `output.txt` (3× (n_i, c) avec même e=3).

**Vuln :** même message chiffré avec `e = 3` vers 3 modules différents. **Attaque de Håstad broadcast** : combiner les 3 congruences par CRT ("glue") → `M = m^3 mod (n1·n2·n3)`, puis comme `m^3 < n1·n2·n3`, racine cubique entière ("extend").

**Résolution :**
1. CRT sur `(c mod n1, c mod n2, c mod n3)` → `C`.
2. `m = iroot(C, 3)` (racine exacte).
3. Décoder `m` en octets.

**Flag :** `NCTF{REDACTED}`

**Note de mapping :** nom alternatif plausible = `weird-rsa` (#394) ; à réaffecter si le flag ne valide pas ici.