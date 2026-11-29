# algorithme123--togocel-legacy

## Faille
Le `protocol.pdf` affirme `MAC = HMAC-MD5(session_key, payload)` et `Code = base64url(payload || tag16)`. En réalité le service « legacy » calcule un MAC naïf **`MD5(key || payload)`**, vulnérable à une **length-extension**. Le champ réservé `escalate=ops` est ce qu'on veut injecter.

## Attaque
1. Se connecter (SSL) et demander un code valide :
   ```
   ncat --ssl <host> 1337
   ISSUE partner
   ```
   Le service renvoie `PAYLOAD: v1|ake2026|msisdn=...|role=partner|ts=...|nonce=...` et `CODE:` = `base64url(payload || tag)`, `tag` = 16 octets = `MD5(key || payload)`.
2. Length-extension sans connaître la clé (`key_len = 16`, confirmé par le PDF « 128-bit ») : on recalcule le MD5 à partir de l'état interne = `tag`, en repartant du padding de `key || payload`, et on ajoute `|escalate=ops`. On obtient :
   - `forged_payload = payload || glue_padding || "|escalate=ops"`
   - `forged_tag = MD5(key || forged_payload)` (valide)
3. `VERIFY base64url(forged_payload || forged_tag)` → le serveur voit `role=partner` puis `escalate=ops`, accorde les privilèges ops et renvoie le flag.

Vérifié hors-ligne avec une clé connue (`MD5(key || forged_payload) == forged_tag`) avant de lancer contre le live.

## Flag
`NCTF{REDACTED}`