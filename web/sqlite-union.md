## sqlite-union (web, 50 pts)

### Analyse
`app.py` expose `GET /api/search?q=` avec une injection SQL évidente :
```sql
SELECT id, name, price FROM products WHERE name LIKE '%' + q + '%'
```
Pas de service live : le secret se trouve directement dans `shop.db` fourni.

### Extraction
La base contient deux tables :
- `products(id, name, price)` — ciblée par l'API
- `secrets(id, label, cipher, xkey)` — la ligne « cachée » (exfiltrable via `UNION SELECT` sur le service live).

```
sqlite3 shop.db "SELECT * FROM secrets;"
1|flag: xor(fromhex(cipher), repeat(xkey))|25263a321e581d06...|kente-souvenirs
```

Le `label` donne la recette : `xor(fromhex(cipher), repeat(xkey))`.

### Déchiffrement
```python
c=bytes.fromhex("25263a321e581d061a183a1d0c1e16081131000d482c071c12010b072d120f08071a3a5e160c071311311b1d0416")
k=b"kente-souvenirs"
print(bytes(b^k[i%len(k)] for i,b in enumerate(c)).decode())
```

### Flag
```
NCTF{REDACTED}
```