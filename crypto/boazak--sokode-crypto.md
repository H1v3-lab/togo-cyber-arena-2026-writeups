## Résumé

La clé maître AES-128 utilisée pour chiffrer les télégrammes est `NCTF{REDACTED}`. Elle a été retrouvée par une attaque par faute différentielle (DFA) sur le round 9 de l'AES, à partir des 16 paires normal/dégradé du fichier `challenge.txt`.

## Analyse

1. `oracle.py` implémente AES-128 en ECB. En mode dégradé (`parity_bit=1`), un octet de l'état est corrompu après `ShiftRows` du round 9, avant `MixColumns`. C'est le modèle classique de DFA de Piret-Quisquater.
2. Chaque paire donne un `CT_NORMAL` et un `CT_DEGRADE` pour le même PT, avec une colonne de faute. Les différences entre les deux chiffrés occupent exactement 4 octets, situés dans la colonne fautive après `ShiftRows` du round 10 (position `r + 4*((c - r) % 4)`).
3. Pour une paire, la faute (ligne `fr`, valeur `e`) donne une différence `M[r][fr]·e` sur chacun des 4 octets. Pour chaque hypothèse `(fr, e)`, on ne garde que les valeurs de K10 qui produisent cette différence. Les 4 octets d'une colonne sont contraints ensemble.
4. Une première tentative supposait une faute constante (même ligne, même valeur) pour toutes les paires : aucune clé n'en est sortie. Les fautes varient d'une paire à l'autre. En imposant la contrainte par paire puis en intersectant les tuples entre paires de la même colonne, on obtient un K10 unique par colonne.
5. K10 = `768ee1d4e9c443781da78876f5a122bc`. L'inversion du key schedule AES-128 donne la clé maître `NCTF{REDACTED}`.

## Vérification

- Le chiffrement normal avec cette clé reproduit les 16 `CT_NORMAL`.
- Pour chacune des 16 paires, une (ligne, valeur) de faute reproduit exactement le `CT_DEGRADE`.
- Le modèle AES utilisé a été vérifié avec le vecteur FIPS-197 (`000102...0f`, `00112233...ff` → `69c4e0d8...c5 5a`).

## Éléments non utilisés

- Le RSA `SESSION_KEY_WRAP` (N, E, C) n'a pas été exploité. Sans factorisation ni clé privée, il ne permet pas de retrouver la clé de chiffrement des télégrammes ici.

## Scripts

- `solve_dfa.py` : première tentative (faute constante), sans résultat. Conservée comme dead end.
- `solve_dfa2.py` : solution finale. Dépend de `solve_dfa.py` (même dossier) pour le modèle AES et l'inversion du key schedule.