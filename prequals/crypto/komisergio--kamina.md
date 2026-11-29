## komisergio--kamina — base64 + XOR répété

**Catégorie :** crypto classique

**Fichiers :** `vigenere_note.txt` (texte base64), `wordlist.txt` (leurre thématique).

**Analyse :** malgré le nom qui évoque Vigenère, le chiffrement réel est un **XOR par clé répétée** après décodage base64. La clé est `KAMINA1914` (thème Kamina / 1914).

**Résolution :**
1. `base64 -d vigenere_note.txt` → octets chiffrés.
2. XOR répétitif avec la clé ASCII `KAMINA1914`.
3. Le clair lisible contient le flag.

**Flag :** `NCTF{REDACTED}`