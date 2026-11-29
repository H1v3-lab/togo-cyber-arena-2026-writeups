## embedding-nn — plus proche voisin d'embeddings

**Catégorie :** ML / data

**Fichiers :** `embed_table.npz`, `README.md`.

**Analyse :** chaque `queries[i]` (vecteur 16D) est l'embedding d'un token. Le plus proche voisin dans `embeddings` (L2 **et** cosinus donnent le même résultat) donne `token_char` → un caractère.

**Résolution :**
1. Charger `embeddings`, `queries`, `token_char` depuis le `.npz`.
2. Pour chaque query, trouver l'indice du plus proche voisin.
3. Concaténer les `token_char` correspondants dans l'ordre des queries.

**Flag :** `NCTF{REDACTED}`