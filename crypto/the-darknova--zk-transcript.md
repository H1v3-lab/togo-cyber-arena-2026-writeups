# the-darknova -- zk-transcript

## Vulnérabilité
`derive_deterministic_nonces` concatène `session_prefix + node_id` sans séparateur. Les preuves 0 (`node1`,`23`) et 2 (`node12`,`3`) donnent toutes deux `node123` → mêmes nonces r1, r2 (T1/T2 identiques), mais le défi Fiat-Shamir (avec `|`) diffère.

## Exploitation
s_i = r_i + c·x_i mod q, donc x_i = (s_i^(0) − s_i^(2)) / (c^(0) − c^(2)) mod q.
Vérification : g^x1 · h^x2 mod p == Y ✔.
Clé = SHA256(f"{x1}:{x2}:zk_master") étendue par chaînage, XOR avec `encrypted_flag`.

Flag : `NCTF{REDACTED}`
(`public_key_canary` ne se déchiffre pas en texte lisible avec cette clé : non pertinent.)