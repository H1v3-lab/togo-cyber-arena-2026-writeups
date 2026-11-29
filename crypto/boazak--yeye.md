> ⚠️ Brouillon rédigé a posteriori (depuis mes notes de résolution). Technique et pièges sûrs ; le flag final s'obtient à l'exécution (HTTP 200 sur `/pay`) — il n'est pas noté ici.

# boazak--yeye — writeup

**Catégorie :** crypto (medium) · créateur *KodjoDoDjango*
**Technique :** length-extension sur `SHA256(secret ‖ data)`

## Reconnaissance
Pas de page d'accueil. Deux points d'entrée :
- `GET /challenge` → renvoie un paiement légitime signé pour un utilisateur **non-admin** : `data` + son `mac = SHA256(secret ‖ data)`.
- `GET /pay` → vérifie le MAC sur `secret ‖ data` et exécute si `user=admin`.

## Vulnérabilité
Le MAC est `SHA256(secret ‖ data)` **sans préfixe de longueur** → **length extension**. En connaissant `mac` et `data`, on peut ajouter `&user=admin` (précédé du padding SHA) et recalculer un MAC valide **sans connaître le secret**, à condition de deviner `len(secret)` (brute-force 1..64).

## Les pièges (ce qui a débloqué)
1. **Transport en hexadécimal.** Le paramètre `msg`/`data` doit être envoyé **en hex** (`bytes.fromhex`), PAS url-encodé en clair. Les octets binaires du padding SHA (`\x80`, octets nuls, champ de longueur 64 bits) sont sinon **corrompus par le décodage UTF-8 de werkzeug** (`errors=replace` → `\x80` devient `U+FFFD`). En hex, tout est ASCII → octets intacts.
2. **Parsing last-wins.** Le query-string est lu en « dernier gagne » : le `&user=admin` ajouté **écrase** le `user=guest` d'origine.
3. **Codes de réponse.** `invalid mac` = 403 (param `msg` absent) · `bad` = 400 (MAC faux **ou** user≠admin) · **flag = 200**.

## Exploitation
Length-extension SHA-256 en **Python pur** (on reprend l'état interne = l'ancien digest comme IV), brute-force de `len(secret)`, envoi du `data` forgé **en hex**. Vérifié octet par octet contre `hashlib` avec un secret connu avant l'envoi → pas besoin de hashpumpy / hash_extender.

(Script complet : voir `solve_yeye.py`.)

## Leçon
Sur une length-extension exposée via HTTP, toujours tenter un **transport hex/base64** du blob binaire : le décodage UTF-8 du framework casse silencieusement les octets ≥ 0x80.