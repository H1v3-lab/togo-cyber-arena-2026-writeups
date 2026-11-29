# boazak--fufu (crypto, easy) — CTF national / pré-qualification

**Résumé** : cookie de session AES-CBC non authentifié (`IV || ciphertext`) ;
un bit-flip sur l'IV transforme le rôle `guest` en `admin` dans le premier bloc déchiffré.

## Analyse

Service web « Fufu » (pas de page d'accueil), deux points d'entrée :
`GET /profile` et `GET /admin`.

- `GET /profile` renvoie `{"cookie":"<128 hex>"}`, soit 64 octets = **IV(16) || ct(48)**
  (3 blocs AES). Deux appels successifs donnent des cookies différents : l'IV est
  aléatoire à chaque fois.
- Le cookie se présente au serveur via le paramètre `?cookie=` :
  `GET /admin?cookie=<hex>` déchiffre et renvoie `{"role":"guest"}`.
  Le cookie n'est pas signé / non authentifié : rien n'empêche de le modifier.

Le bloc 0 du plaintext contient le champ `role`. En AES-CBC,
`P0 = Dec(C0) XOR IV`, donc modifier l'IV permet de changer le bloc 0 **octet par
octet** sans toucher au ciphertext (les blocs suivants, eux, seraient corrompus, mais
ici le `role` tient entièrement dans le bloc 0).

Piège rencontré : le plaintext n'est pas `{"role":"guest"}` mais `{"role": "guest"`
(avec un **espace** après `:`), donc `guest` commence à l'**offset 10** du bloc, pas 9.
On localise l'offset par un balayage (flip d'un octet d'IV, voir quand la réponse
change) puis on applique le XOR `guest ⊕ admin` à la bonne position.

## Exploitation

```python
#!/usr/bin/env python3
# forge un cookie admin à partir d'un cookie guest frais
import sys, json, urllib.request

HOST = "https://PLACEHOLDER_HOST"   # instance fournie par la plateforme

def get_cookie():
    r = urllib.request.urlopen(HOST + "/profile")
    return json.load(r)["cookie"]

def forge(hexcookie, off=10):
    c = bytes.fromhex(hexcookie)
    iv, ct = bytearray(c[:16]), c[16:]
    g, a = b"guest", b"admin"
    for k in range(5):            # 'guest' @ offset 10 dans {"role": "guest"
        iv[off + k] ^= g[k] ^ a[k]
    return (bytes(iv) + ct).hex()

def admin(hexcookie):
    return urllib.request.urlopen(HOST + "/admin?cookie=" + hexcookie).read().decode()

c = get_cookie()
print(admin(forge(c)))           # -> renvoie le flag
```

`GET /admin?cookie=<forgé>` renvoie le flag.

## Flag

`NCTF{REDACTED}` (flag réel obtenu lors du solve, masqué ici).
