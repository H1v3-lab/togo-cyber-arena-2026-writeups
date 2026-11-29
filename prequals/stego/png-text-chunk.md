## png-text-chunk — chunks tEXt cachés

**Catégorie :** stégo / forensics

**Fichier :** `badge.png` (l'image visible, un dégradé, est un leurre).

**Analyse :** le PNG contient des chunks ancillaires `tEXt` nommés `frg00`..`frg09` (5 caractères chacun = 50 au total).

**Résolution :**
1. Parcourir les chunks PNG, extraire les `tEXt` `frg00`→`frg09`.
2. Concaténer dans l'ordre → 50 caractères.
3. Décoder en **base85 (RFC1924 / b85)**.

**Flag :** `NCTF{REDACTED}`