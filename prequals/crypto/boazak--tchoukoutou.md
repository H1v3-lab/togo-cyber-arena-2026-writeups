## boazak--tchoukoutou — RSA petit exposant (cube root)

**Catégorie :** crypto (RSA)

**Fichier :** `challenge.txt` (n, e, c).

**Vuln :** `e = 3` et message court → `m^3 < n`, donc `c = m^3` exactement (pas de réduction modulo). Racine cubique entière directe.

**Résolution :**
```python
from gmpy2 import iroot
m, exact = iroot(c, 3)   # exact == True
flag = int(m).to_bytes((int(m).bit_length()+7)//8, 'big')
```

**Flag :** `NCTF{REDACTED}`

**Note de mapping :** le flag contient `TCH0UK0UT0U` → challenge *tchoukoutou*. À réaffecter à `rsa-beginer` (#392) si besoin.