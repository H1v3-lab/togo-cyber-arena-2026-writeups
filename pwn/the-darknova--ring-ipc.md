# the-darknova--ring-ipc (pwn)

## Résumé
Vérificateur de frames IPC hex sur un ring buffer de 256 octets. Un index de hash non masqué active un chemin « wrap » ; avec `flags=0x8001` et `magic ^ tag == 0x52494e47`, le coffre s'ouvre.

## Protections
Partial RELRO, Canary, NX, PIE — logique de vérif, pas de RCE mémoire.

## Protocole
- Max 3 frames hex (16..480 chars, longueur paire).
- Header LE : `uint32 magic`, `uint16 payload_len`, `uint16 flags` + payload.
- `magic == 0xdeadc0de` → leurre `NCTF{REDACTED}`.

## Condition d'unlock
1. Écriture ring avec `write_pos & 0xff`.
2. Hash avec compteur **non** masqué : si index `> 0xff` → `rol5(tag) ^ (b+0x3d)`.
3. `end > 0x100` && `flags == 0x8001` && `magic ^ tag == 0x52494e47` (« RING »).

## Exploit
1. Frame 1 : 200 zéros (avance write_pos).
2. Frame 2 : `flags=0x8001`, payload pour `end>0x100`, `magic = tag ^ RING`.
3. Ligne vide.

Local : `python3 work/solve.py --local` → `Vault Unlocked` / `NCTF{REDACTED}`.
Remote : en attente d'`instance_info` pour le flag réel.
