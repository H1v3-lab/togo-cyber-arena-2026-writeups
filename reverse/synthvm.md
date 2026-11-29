# synthvm (reverse, 500) : NCTF{REDACTED}

1. **VM** : bytecode à 0x2260 (.rodata). Les opcodes sont remappés à l'exécution par `perm1` (Fisher-Yates + xorshift32, graine 0x1f3d5b79). La S-box `perm2` utilise la graine 0xc0ffee42. J'ai dumpé les tables avec gdb (point d'arrêt base+0x114b).
2. **Décodage** : la table 0x2040 donne le format des opérandes (immédiats en varint 7 bits, bit0 = continuation) et la table 0x2108 la sémantique des 0x4f opcodes. J'ai écrit un émulateur Python complet (`vm.py`).
3. **Programme** : lecture de 42 caractères, puis 18 tours de chaînage octet par octet `x = rol8(sbox[(b+prev)&0xff], r) ^ k`. La vérification réelle est à 0x41c8 (`jne` → "Denied" à 0x43cc). Le bloc 0x43f0 (xor 0x5a) est un leurre jamais atteint.
4. **Inversion** : la dépendance est causale, donc j'ai cherché la clé octet par octet dans l'émulateur en m'arrêtant à pc = 0x41c8.
5. **Vérification** : `printf 'NCTF{REDACTED}' | ./synthvm` affiche `Access granted`.
