# boazak-bassar (crypto) — CTF national / pré-qualification

**Résumé** : attaque de Håstad par diffusion (broadcast) sur RSA avec petit exposant
`e = 3` — le même message clair chiffré sous trois modules différents permet de retrouver
`m^3` par le théorème des restes chinois (CRT), puis `m` par simple racine cubique entière.

## Analyse
Énoncé du challenge (« trois forges, trois modules, mais le même message ») : un message
secret a été chiffré **trois fois** en RSA avec le même exposant public dérisoire `e = 3`,
chaque destinataire ayant son propre module `n_i` mais le même clair `m`. Les données
(`challenge.txt`) donnent les trois couples `(n_i, c_i)` :

```
c1 = m^3 mod n1
c2 = m^3 mod n2
c3 = m^3 mod n3
```

Comme `e = 3` et qu'on dispose de `e = 3` chiffrés sous modules copremiers, le CRT donne
`C = m^3 mod (n1·n2·n3)`. Or `m < n_i` pour chaque `i`, donc `m^3 < n1·n2·n3` : la
réduction modulaire n'a rien tronqué, et `C` vaut exactement `m^3` dans les entiers. Il
suffit alors d'extraire la racine cubique entière pour retrouver `m`, puis de le convertir
en octets.

## Exploitation
Script de solve (reconstruit à partir de la méthode retrouvée dans les sessions ; lit
`challenge.txt`, aucune valeur en dur) :

```python
#!/usr/bin/env python3
"""Håstad broadcast attack (e=3) sur boazak--bassar : CRT + racine cubique."""
from math import prod
from sympy.ntheory.modular import crt
from sympy import integer_nthroot

# n1,c1,n2,c2,n3,c3 chargés depuis challenge.txt
ns = [n1, n2, n3]
cs = [c1, c2, c3]

C, _ = crt(ns, cs)              # C = m^3 mod (n1*n2*n3)
m, exact = integer_nthroot(int(C), 3)
assert exact, "racine cubique non exacte — modules non copremiers ou message trop grand"

flag = m.to_bytes((m.bit_length() + 7) // 8, "big")
print(flag.decode(errors="replace"))
```

(équivalent sans SymPy : CRT à la main sur les trois modules, puis `gmpy2.iroot(C, 3)`.)

Les trois modules sont copremiers deux à deux, la racine cubique est exacte, et `m`
reconverti en octets donne un texte commençant par `NCTF{REDACTED}`.

> Les valeurs numériques `(n1,c1,n2,c2,n3,c3)` du challenge sont disponibles dans
> `challenge.txt` de l'instance / les sessions de résolution ; elles ne sont pas recopiées
> ici car non nécessaires à la compréhension de la méthode.

## Flag
`NCTF{REDACTED}` (flag réel obtenu lors du solve — forme `NCTF{REDACTED}` —, masqué ici).
