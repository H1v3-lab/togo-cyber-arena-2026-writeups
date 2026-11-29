# algorithme123--kpepsi-clearing — FLAG OBTENU

## Flag
`NCTF{REDACTED}`

## Méthode
1. **Réutilisation de nonce ECDSA P-256** : dans `transactions.log`, les signatures de `TX-2026-10007` et `TX-2026-10028` partagent le même `r` (`46ff271f683132af6ac0ad25b5514e4117e0db12353f8922b933400ac0925a52`) ⇒ même `k`.
2. **Récupération de la clé privée** : `k=(z1-z2)/(s1-s2) mod n`, `d=(s1*k-z1)/r mod n` avec `z_i=SHA256(body_i) mod n`. `d=0x99a8d56973f871e9a20badbb8ff12fdb83715251b41870fe0e8e8a261aca65cc`. La clé publique dérivée correspond exactement à `public_key.pem`.
3. **Forge** : body contenant `TO=NCTF-OPS` et `REF=NCTF` (champs exigés par protocol.pdf), **TS = heure courante** (sinon `ERR window`), signé avec `d`.
4. **Envoi** : `VERIFY <body>||<r hex>||<s hex>` via `ncat --ssl jacfvvgymywyuiid.t.ctf.tg 1337` → réponse `TRANSFER ACCEPTED` + flag.

Body gagnant (TS variable) :
```
TXID=TX-2026-99999|FROM=KPSSI-100000|TO=NCTF-OPS|AMOUNT=1|TS=<now>|NONCE=00000000|REF=NCTF
```