# deeplink-guard

## Approche
L’IPA ne contient pas d’exécutable : uniquement `Info.plist`, `Secrets.plist` et `DeepLinkRouter.swift` reconstruit. L’analyse se limite à lire ces trois fichiers et à rejouer le déchiffrement en local.

## Deeplink
- scheme `vaultapp`, host `unlock`, path `/grant`, `code=s3cr3t-grant-0x5f`
- URL : `vaultapp://unlock/grant?code=s3cr3t-grant-0x5f`
- Clé XOR = forme canonique (`path` sans `/` initial via `dropFirst()`)

## Crypto
`Secrets.plist` → ciphertext base64. Keystream : pour chaque index `i`, `SHA256(canonical || byte(i//32))[i%32]`, XOR octet par octet → grant code UTF-8.

## Flag
`NCTF{REDACTED}`
