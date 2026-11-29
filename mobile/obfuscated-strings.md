# obfuscated-strings (mobile)

## Résumé
L'`app.apk` embarque le manifeste et les sources Java « décompilées ». La license (flag) est reconstruite à runtime par `StringFog.unfog()` à partir de bytes obfuscqués.

## Analyse
Contenu de l'APK après `unzip` :
- `AndroidManifest.xml` — package `com.stashbox.app`, activité `MainActivity`
- `sources/com/stashbox/app/MainActivity.java` — appelle `StringFog.unfog()` pour obtenir la license
- `sources/com/stashbox/app/StringFog.java` — tableau `DATA[]` + déobfuscation

Algorithme `unfog()` pour chaque index `i` :
1. `x = DATA[i] ^ 0xA5`
2. rotate-right de `r = (i % 5) + 1` bits
3. `x = (x - (i * 7 + 3)) & 0xFF`

## Solve
Réimplémentation Python du même algorithme → `NCTF{REDACTED}`.

## Flag soumis
`NCTF{REDACTED}` (confidence: high)
