# calldata-cache (blockchain) — CTF national / pré-qualification

**Résumé** : décodage manuel du calldata d'une transaction Ethereum selon l'encodage ABI pour récupérer l'argument `string note` caché.

## Analyse
Le challenge fournit :
- `NotesRegistry.sol` : un contrat avec une seule fonction
  `store(uint256 id, address who, string calldata note)` qui émet un event `Stored`.
- `abi.json` : l'ABI de cette fonction.
- `calldata.txt` : le calldata brut d'une transaction capturée appelant `store`.

Tout est hors-ligne : il n'y a aucune instance à interroger, il suffit de décoder le
calldata à la main en suivant les règles d'encodage ABI (sélecteur 4 octets, puis mots de
32 octets ; les types dynamiques comme `string` sont placés à un offset, avec longueur + données).

## Exploitation
Structure du calldata (`calldata.txt`), mot par mot :

```
0x00c63b11                          # sélecteur de store(uint256,address,string)
mot 0 : …2a                         # id = 42
mot 1 : …c0ffee99                   # who = 0x00000000000000000000000000000000c0ffee99
mot 2 : …60                         # offset de l'argument dynamique note = 0x60
mot 3 : …22                         # longueur de note = 34 octets
mots 4+ : <34 octets UTF-8>         # la valeur de note (= le flag), puis padding
```

Décodage mot par mot :
- `0x00c63b11` : sélecteur de `store(uint256,address,string)`.
- `id = 0x2a = 42`.
- `who = 0x00000000000000000000000000000000c0ffee99`.
- `0x60` : l'argument dynamique `note` commence 0x60 (96) octets après le début de la zone
  des arguments (soit juste après les 3 premiers mots).
- `0x22 = 34` : longueur de `note` en octets.
- Les 34 octets suivants, décodés en ASCII/UTF-8, donnent directement le flag
  (ils commencent par `4e4354467b` = `NCTF{REDACTED}`).

Décodage en une ligne (sans exécuter quoi que ce soit depuis le dossier des fichiers non fiables) :

```python
# calldata lu depuis calldata.txt
cd = bytes.fromhex(open("calldata.txt").read().strip()[2:])
length = int.from_bytes(cd[4+0x80:4+0xa0], "big")      # 0x22 = 34
note = cd[4+0xa0 : 4+0xa0+length].decode()             # le flag
print(note)
```

La longueur annoncée (34) correspond exactement aux 34 caractères du flag récupéré.

## Flag
`NCTF{REDACTED}` (flag réel obtenu lors du solve, masqué ici).
