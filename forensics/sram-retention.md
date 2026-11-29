# SRAM Retention

1. En-tête : `AE32`, NBANKS=5, VAULT_LEN=0x24=36, STRIDE=3, HCK=0x17 (somme des 7 octets mod 256, OK).
2. Table des bases (u16 LE en 0x08) : 0x100,0x300,0x180,0x260,0x380 -> phys = 1024 - valeur = 0x300,0x100,0x280,0x1a0,0x80, ce qui correspond aux tags `BNK\x00`..`BNK\x04`.
3. Octet k de la clé = bank[k%5] + 4 + (k//5)*3.
4. Résultat : `NCTF{REDACTED}`.

Validation : les 6 samples se décodent en texte lisible (HELLO_AE32_WORLD, retention-check-abc, bank0/bank1/bank2, AE-32 register file, deinterleave_me_now_ok, vault=noncontiguous).
Leurre : `NCTF{REDACTED}` en clair dans le bruit en 0x40 (repéré par strings).