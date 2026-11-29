# heap-note (pwn, glibc 2.31)

## Résumé
Service de notes : `alloc`/`free`/`edit`/`view` sur 16 slots fixes. No-PIE, Partial RELRO, glibc 2.31 (Ubuntu `2.31-0ubuntu9.18`, fourni). Aucun flag dans le binaire : il faut **détourner le flux vers `win()`** (0x4012b6), que le service vérifie avant d'imprimer le flag lu dans l'environnement (`getenv("FLAG")`).

## Vulnérabilité
`do_free` (0x401543) appelle `free(notes[i])` **sans remettre `notes[i]` à NULL**. Donc `do_view` (0x401684) et `do_edit` (0x4015c3) continuent d'opérer sur des chunks libérés :
- **UAF read** (view) → fuite d'adresses,
- **UAF write** (edit, écrit exactement `sizes[i]` octets via `read_n`) → empoisonnement de tcache,
- double-free possible.

glibc 2.31 → pas de safe-linking : le `fd` d'une entrée tcache est un pointeur brut. (Il y a un contrôle de clé tcache, mais on ne reposte pas le même chunk, donc non déclenché.)

## Exploit
1. `alloc(0, 0x500)` (chunk 0x510, trop gros pour tcache), `alloc(1, 0x20)` (garde contre consolidation avec le top), `free(0)` → chunk 0 en unsorted bin.
2. `view(0)` → fuite = `main_arena+96`. `libc_base = leak - 0x1ecbe0`.
3. `alloc(2,0x20)`, `alloc(3,0x20)`, `free(2)`, `free(3)` → tcache[0x30] : tête→3→2.
4. `edit(3, p64(__free_hook))` (complété à 0x20 octets) → `fd` du chunk 3 = `&__free_hook`.
5. `alloc(4,0x20)` (renvoie chunk 3), `alloc(5,0x20)` (renvoie `&__free_hook`).
6. `edit(5, p64(win))` → `__free_hook = win`.
7. `free(1)` → `__free_hook(ptr)` = `win()` → impression du flag.

Offsets (libc fourni) : `__free_hook = 0x1eee48`, décalage fuite unsorted = `0x1ecbe0`.

## Statut
Exploit validé en local (flag d'environnement imprimé via `win()`). En attente de l'instance distante pour récupérer le vrai flag. Script : `solve.py` (usage distant : `python3 solve.py REMOTE <host> <port>`).