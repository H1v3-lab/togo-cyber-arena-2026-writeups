# oxdefault--overheard (misc)

## Résumé
Capture 802.11 WPA2 + deux serveurs TLS internes. Le secret est une note HTTP postée sur `console.corpnet.local`, accessible après déchiffrement Wi‑Fi puis TLS (clés RSA cassées via GCD).

## Étapes

1. **PSK Wi‑Fi** (`wifi-psk.txt`) : SSID `CorpNet`, PSK `Pr1nt3r-2024!`.
2. **Déchiffrement 802.11** : handshake EAPOL présent → `airdecap-ng -e CorpNet -p 'Pr1nt3r-2024!' capture.pcapng`.
3. **Trafic** : deux flux TLS 1.2 `TLS_RSA_WITH_AES_128_CBC_SHA` :
   - `mail.corpnet.local` (10.0.0.2) — handshake seul
   - `console.corpnet.local` (10.0.0.1) — handshake + Application Data
4. **GCD RSA** : les deux modules 2048 bits partagent un facteur premier → clés privées reconstruites.
5. **TLS** : ClientKeyExchange → premaster → EMS master secret → AES‑CBC ; POST `/console/notes` contient le flag.

## Flag
`NCTF{REDACTED}`
