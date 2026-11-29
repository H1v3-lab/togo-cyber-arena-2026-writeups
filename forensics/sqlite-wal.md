## Résolution

1. `strings app.db` : la ligne `recovery_token` contient `FBkOHCEtKGsuaQVuMmluPgU2aj0FNmluMSkFajY+BShqLSc=` (valeur d'origine). `strings app.db-wal` : la même ligne contient `REDACTED-by-dlp-policy` (mise à jour plus récente, non checkpointée).
2. Décodage base64, puis XOR avec une clé d'un octet. Le texte clair connu `NCTF{REDACTED}`

```python
import base64
d=base64.b64decode('FBkOHCEtKGsuaQVuMmluPgU2aj0FNmluMSkFajY+BShqLSc=')
print(bytes(c^0x5a for c in d))
```