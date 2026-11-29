# OCI layer timebomb

1. `tar -xf image_layers.tar` → manifest.json, config.json, layers/layer{1,2,3}.tar.
2. layer1 : `app/flag.txt` = `NCTF{REDACTED}` → leurre évident (« trap »), supprimé par whiteout `.wh.flag.txt` en layer2.
3. layer3 : opaque whiteout `app/.wh..wh..opq` + un fichier dont l'en-tête ustar s'appelle `public/readme.txt` mais dont l'en-tête PAX remplace le chemin par `vault/payload.enc` et ajoute des mots-clés inconnus :
   - `darknova.vault.key=7a4b1c8e9f2d3a5e`
   - `darknova.vault.schema=xor-chunked-v1`
   (visible via `strings layer3.tar`, tar affiche « Ignoring unknown extended header keyword »).
4. XOR du payload (42 octets) avec la clé ASCII `7a4b1c8e9f2d3a5e` répétée → `NCTF{REDACTED}`.
