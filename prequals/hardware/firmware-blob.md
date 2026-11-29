## firmware-blob — unpack firmware + XOR de section

**Catégorie :** hardware / reversing firmware

**Fichier :** `firmware.bin`.

**Analyse :** format maison **"FWB1"** avec une table de sections (`.boot`, `.key`, `.flag`). Chaque section a un flag `encrypted`. La section `.flag` (encrypted=1) est XORée avec la clé 4 octets de la section `.key`, répétée.

**Résolution :**
1. Parser l'en-tête FWB1 et la table de sections.
2. Extraire `.key` = `5a 13 a7 6c`.
3. XOR de `.flag` avec cette clé 4 octets répétée.

**Flag :** `NCTF{REDACTED}`