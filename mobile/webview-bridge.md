# webview-bridge (#160)

## Résumé
APK miniature (assets WebView + bridge Java décompilé). Un seul appel `AndroidBridge.getSecret(token)` révèle le secret premium (= flag).

## Analyse
- `WebActivity` charge `file:///android_asset/index.html` et injecte `JsBridge` sous le nom `AndroidBridge`.
- `assets/app.js` appelle `getSecret` avec le token fixe `brg_2f9a_unlock_token`.
- `JsBridge.java` stocke un ciphertext Base64 `ENC` et le déchiffre par XOR avec `SHA-256(token || byte(i/32))[i%32]` pour chaque octet.

## Exploitation
Reproduire localement le déchiffrement (pas besoin de device/réseau) avec le token du JS et `ENC` du Java → flag.

## Flag
`NCTF{REDACTED}`
