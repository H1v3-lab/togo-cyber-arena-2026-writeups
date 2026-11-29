## native-xor — APK JNI, inversion SBOX + XOR

**Catégorie :** mobile / reverse

**Fichier :** `nativegame.apk` (contient `MainActivity.java`, `lib/arm64-v8a/`, `assets/enc.bin` 31 octets).

**Analyse :** le JNI `checkFlag` calcule `enc[i] = SBOX[(flag[i] + i) ^ KEY[i%6]]`. SBOX est une permutation (inversible), `KEY = 13 37 42 9a 5c e1`.

**Résolution :** inverser l'opération :
```
flag[i] = (INV_SBOX[enc[i]] ^ KEY[i % 6]) - i
```
appliqué sur les 31 octets de `enc.bin`.

**Flag :** `NCTF{REDACTED}`