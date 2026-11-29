## flask-unsign — forge de session Flask

**Catégorie :** web

**Fichiers :** `app.py`, `session_cookie.txt`.

**Vuln :** `secret_key` codé en dur dans `app.py` : `s3cr3t-flask-signing-key-do-not-share-8842`. Le cookie de session (itsdangerous) est donc forgeable.

**Résolution :**
1. Récupérer le secret depuis `app.py`.
2. Re-signer une session `{"uid":7,"role":"admin"}` avec ce secret (le cookie fourni est `{"uid":7,"role":"guest"}`).
3. Accéder à `/admin/flag`, qui "unseal" le flag : keystream `SHA256(secret | "panel-seal")` XOR `SEALED_FLAG_HEX`.

**Flag :** `NCTF{REDACTED}`