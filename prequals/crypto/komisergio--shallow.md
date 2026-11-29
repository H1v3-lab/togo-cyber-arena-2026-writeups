## komisergio--shallow — DLP / Diffie-Hellman (Pohlig-Hellman)

**Catégorie :** crypto (logarithme discret)

**Fichiers :** `pubkey.txt`, `river.enc`, `orders.enc`.

**Vuln :** `p-1 = (2·3·5·7·11·13·17·19·23·29·31·37·41·43)·Q` avec Q premier ~160 bits (le "deep current", ordre q, incassable). Le secret `x` est censé vivre dans le sous-groupe d'ordre q, **mais x est en réalité petit** (x < produit des petits premiers ≈ 1.3e16). **Pohlig-Hellman sur la partie lisse** récupère x entièrement.

**Résolution :**
1. Factoriser la partie lisse de `p-1`.
2. Pohlig-Hellman → `x = 5899745426912701` (vérifié : `g^x ≡ A mod p`).
3. `river.enc` = AES-CBC, clé = `SHA256(x en big-endian minimal)`, IV = 16 premiers octets, padding PKCS7.

**Flag :** `NCTF{REDACTED}`

**Note :** `orders.enc` ne se déchiffre pas avec cette clé — probablement leurre chiffré avec la clé du vrai sous-groupe d'ordre q (non récupérable).