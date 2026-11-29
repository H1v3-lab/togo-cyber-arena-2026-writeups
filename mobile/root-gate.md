# root-gate — writeup

## Énoncé
`securebank.apk` refuse d'afficher son unlock code sur appareil rooté. Récupérer le code affiché sur un appareil non-rooté (= flag). Format `NCTF{REDACTED}`.

## Analyse
L'APK (≈1,7 Ko) n'est pas un APK Android complet : ZIP contenant
- `AndroidManifest.xml` (package `com.securebank.app`)
- `res/values/strings.xml` (`secure_payload` Base64)
- `sources/.../BuildConfig.java` et `MainActivity.java` (jadx)

### Branche root (leurre)
`isTampered()` / RootBeer → `show("NCTF{REDACTED}")` — dead-end, pas le flag.

### Branche non-rootée
```java
byte[] key = BuildConfig.RELEASE_CHANNEL.getBytes(); // "prod-ch_88f2a"
byte[] ct = Base64.decode(getString(R.string.secure_payload), 0);
for (int i = 0; i < ct.length; i++) {
    MessageDigest md = MessageDigest.getInstance("SHA-256");
    md.update(key);
    md.update(new byte[] { (byte) (i / 32) });
    byte ks = md.digest()[i % 32];
    out[i] = (byte) (ct[i] ^ ks);
}
show(new String(out));
```

Payload : `4OVVlyypa9lFs0+tJQx8dlLJ43CW+JIIPetFsiX2KtA=`

## Résultat
`NCTF{REDACTED}`
