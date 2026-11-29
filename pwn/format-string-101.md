## format-string-101 (pwn)

Service « pwn-as-a-service » (un process par connexion TCP). La bannière imprime l'adresse de `auth` (binaire `-no-pie`, `.bss` fixe) et un `nonce` 32 bits tiré au hasard à chaque connexion. On gagne quand `auth == nonce` ; le service ne lit alors `FLAG` (par équipe, jamais compilé dans le binaire) qu'après avoir vérifié l'effet. Le flag codé en dur `NCTF{REDACTED}` dans `debug_dump()` est un leurre (fonction jamais appelée) : écarté d'emblée.

Vulnérabilité : `printf(buf)` avec `buf` contrôlé par l'attaquant (chaîne de format), 16 lignes de 256 octets via `fgets`.

Primitive : écriture arbitraire par `%n`. L'offset de `buf[0]` est l'argument printf 6 (`%6$p` → `AAAAAAAA`). Comme `auth` et le `nonce` changent à chaque connexion, on lit la bannière et on construit le payload en direct.

Payload (une seule ligne) : deux écritures 16 bits (`%hn`) qui posent le mot bas puis le mot haut du nonce, puis bourrage jusqu'à l'offset de pile et `p64(&auth)` / `p64(&auth+2)`. À cause du compteur cumulatif de `printf`, `count1 = nonce & 0xffff`, `count2 = (nonce>>16) - count1 (mod 65536)`. Le NUL de `p64(&auth)` arrête l'analyse de format mais pas la lecture des arguments de pile.

Vérification : exploit lancé contre l'instance live du hub (`solve.py HOST PORT`). Sortie du service :
```
[*] auth=0x40360c nonce=0x53d66d0b
[+] auth overwritten -- effect verified by the service.
[+] flag: NCTF{REDACTED}
```
Rejoué localement (binaire reconstruit depuis `chall.c`, `solve.py --local ./chall`) : « auth overwritten -- effect verified » et le `FLAG` d'environnement est renvoyé, ce qui valide la primitive hors réseau. Le flag réel (per-team) est émis par le service live ; il est masqué ici.

Flag : `NCTF{REDACTED}` (masqué — voir la sortie du service).
