# komisergio--shallow (crypto, medium) — CTF national / pré-qualification

**Résumé** : Diffie-Hellman dont `p-1` est lisse (presque entièrement produit de
petits premiers) ; la clé privée `x` vit en réalité dans la partie lisse, donc
Pohlig-Hellman la récupère intégralement — le « courant profond » d'ordre `q` est un leurre.

## Analyse

Fichiers fournis : `pubkey.txt` (p, g, A = gˣ mod p, et un générateur `g_q` « du
courant profond ») et `river.enc` (80 octets). Un oracle réseau (`ncat --ssl`) est
proposé mais s'avère **inutile** (et l'instance avait expiré au moment du solve).

`p` fait ~214 bits. L'histoire du griot (« cent gués peu profonds, un seul courant
profond ») décrit la factorisation de `p-1` :

```
p-1 = 2·3·5·7·11·13·17·19·23·29·31·37·41·43 · q
q   = 1432169896408345520421514629998326022891799177551   (premier, ~160 bits)
```

Les 14 petits premiers = les « gués peu profonds » (partie lisse). `q` = le « courant
profond » ; `g_q` engendre bien le sous-groupe d'ordre `q` (`g_q^q ≡ 1`).

Le griot prétend que le secret « chevauche le courant profond et ne peut être franchi ».
C'est le bluff central : on applique Pohlig-Hellman sur la **seule partie lisse** et on
vérifie que `g^x == A` exactement — donc `x` n'a aucune composante sur `q`, il est
entièrement dans les ~54 bits lisses. `g_q` ne sert nulle part : pur décor.

## Exploitation

Étape 1 — récupérer `x` par Pohlig-Hellman sur les petits facteurs + CRT :

```python
from functools import reduce

p = 18736736941112975355948146170840899734557629462200018283315496531
g = 16326998516218999779682044863524121912387380625157210997950312047
A = 9834203014839060825352429660836264532717980906418421253742877219
smalls = [2,3,5,7,11,13,17,19,23,29,31,37,41,43]
n = p - 1

res, mods = [], []
for r in smalls:
    cof = n // r
    gg, hh = pow(g, cof, p), pow(A, cof, p)   # ordre r
    e, d = 1, None
    for k in range(r):
        if e == hh: d = k; break
        e = e * gg % p
    res.append(d); mods.append(r)

def crt(rs, ms):
    M = reduce(lambda a, b: a*b, ms)
    return sum(r*(M//m)*pow(M//m, -1, m) for r, m in zip(rs, ms)) % M

x = crt(res, mods)
assert pow(g, x, p) == A            # vrai : x est entièrement dans la partie lisse
# x = 5899745426912701  (54 bits)
```

Étape 2 — déchiffrer `river.enc`. La clé est `SHA256(str(x))` (le **décimal ASCII**
de x, pas ses octets bruts), AES-256-CBC, IV = 16 premiers octets du fichier :

```python
import hashlib
from Crypto.Cipher import AES

ct = open("river.enc", "rb").read()
key = hashlib.sha256(str(x).encode()).digest()   # SHA256 de la chaîne décimale
iv, body = ct[:16], ct[16:]
pt = AES.new(key, AES.MODE_CBC, iv).decrypt(body)
print(pt)                                         # flag + padding PKCS#7
```

## Flag

`NCTF{REDACTED}` (flag réel obtenu lors du solve, masqué ici).
