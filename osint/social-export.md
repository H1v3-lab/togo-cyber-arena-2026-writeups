# social-export (osint)

## Énoncé
Deux exports saisis : Telegram (`telegram_export.json`) et Mastodon (`mastodon_export.json`). Une « backup key » chiffrée est dans Telegram ; une mauvaise OPSEC permet de relier les comptes et de déchiffrer le contenu en clair (= flag).

## Corrélation OPSEC
- Telegram `night_courier_tg` : `email_on_file` = `s.scribe.228@mailtg.tg`
- Mastodon `shadowscribe` : même email ; note : « je change de pseudo partout, mais jamais d'adresse mail »

Le pivot est donc l'email partagé → username Mastodon `shadowscribe`.

## Déchiffrement
Message Telegram id=3 :
```
backup key (ne pas perdre) hex=3d2b35221404120e1736070812010d3b0b1e15052d01030b1704043b1718013c0200140a0715
```

XOR répétitif avec `shadowscribe` :

```python
ct = bytes.fromhex("3d2b35221404120e1736070812010d3b0b1e15052d01030b1704043b1718013c0200140a0715")
key = b"shadowscribe"
pt = bytes(c ^ key[i % len(key)] for i, c in enumerate(ct))
# NCTF{REDACTED}
```

## Flag
`NCTF{REDACTED}`
