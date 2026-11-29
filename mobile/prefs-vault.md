## prefs-vault (#150)

### Résumé
Token de session chiffré dans SharedPreferences, déchiffré avec le code fourni (`TokenStore.java`). Flag = plaintext RC4.

### Étapes
1. Extraire `quicknotes.apk` (ZIP) → `vault_prefs.xml` + `TokenStore.java`.
2. Relire `readToken` : clé `SHA-256("app_pepper_v2_9c1f" || device_salt)`, cipher RC4, `enc_token` en Base64.
3. Prefs : `device_salt=a1b2c3d4e5f60718`, `enc_token=FYyrkYZ6g38dau6w6V8tNm5PyO/qIJE9/ORSoL4RkIM=`.
4. Exécuter `solve.py` → `NCTF{REDACTED}`.

### Flag
`NCTF{REDACTED}`
