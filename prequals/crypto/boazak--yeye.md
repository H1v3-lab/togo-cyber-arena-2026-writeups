# boazak-yeye (crypto) — CTF national / pré-qualification

**Résumé** : SHA-256 length extension attack — le service signe `MAC = SHA256(secret || data)`
sans HMAC, ce qui permet de forger un MAC valide pour `data || padding || données ajoutées`
sans connaître le secret, en reprenant l'état interne de SHA-256 à partir du MAC publié.

## Analyse
Le service expose un endpoint `/pay?mac=<hex>&data=<msg>` qui vérifie un MAC construit
naïvement comme `SHA256(secret || message)`. On connaît un couple valide :

- `message = "amount=1000&user=guest"`
- `MAC = b4776addd3c88ddbf4df5830d5a36a083ce90cefd30ba03612a2c6627b2c26bd`

SHA-256 étant une construction de Merkle–Damgård, le MAC *est* l'état interne final du
hash. On peut donc « continuer » le calcul : en ré-initialisant l'état à partir du MAC et en
ajoutant du padding + un suffixe, on obtient `SHA256(secret || message || pad || suffixe)`
— un MAC valide pour un message forgé qu'on n'a jamais fait signer. L'objectif est
d'ajouter `&user=admin` pour passer d'un utilisateur `guest` à `admin`.

La seule inconnue est la longueur du secret ; on la brute-force sur une plage raisonnable.
La longueur gagnante est **28 octets**.

## Exploitation
Deux implémentations ont été retrouvées. La plus propre utilise `hashpumpy` (`solve2.py` /
`solve3.py`) ; une version autonome ré-implémente SHA-256 (`solve.py`). Instance en
placeholder.

```python
#!/usr/bin/env python3
"""SHA-256 length extension sur boazak--yeye (via hashpumpy)."""
import hashpumpy, urllib.parse, subprocess

MAC    = "b4776addd3c88ddbf4df5830d5a36a083ce90cefd30ba03612a2c6627b2c26bd"
MSG    = b"amount=1000&user=guest"
APPEND = b"&user=admin"
HOST   = "https://<instance>.t.ctf.tg"       # placeholder

for kl in range(1, 65):                       # longueur du secret inconnue -> brute
    new_mac, new_msg = hashpumpy.hashpump(MAC, MSG, APPEND, kl)
    encoded = urllib.parse.quote(new_msg, safe="")
    for param in ("data", "msg"):
        url = f"{HOST}/pay?mac={new_mac}&{param}={encoded}"
        try:
            out = subprocess.check_output(["curl", "-s", url], timeout=10).decode()
        except Exception:
            continue
        if "invalid" not in out.lower() and "bad" not in out.lower():
            print(f"[+] key_len={kl} param={param}: {out}")
            raise SystemExit
```

`hashpumpy.hashpump` recalcule à la fois le MAC forgé et le message forgé
(`"amount=1000&user=guest" + glue_padding + "&user=admin"`). Le `&user=admin` ajouté en fin
de query string écrase le paramètre `user` côté serveur (last-wins), ce qui élève les
privilèges. La requête acceptée (key_len = 28) renvoie la réponse contenant le flag.

> Note : `solve.py` fait la même chose avec une implémentation maison de la fonction de
> compression SHA-256 et de son padding Merkle–Damgård (`sha256_pad`), utile si `hashpumpy`
> n'est pas installé.

## Flag
`NCTF{REDACTED}` (flag réel obtenu lors du solve, masqué ici).
