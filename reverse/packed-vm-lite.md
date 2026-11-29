# packed-vm-lite (reverse)

1. `main` (0x1120) lit une ligne, retire \r\n, puis lance une VM à pile : bytecode de 0x4d octets à `.rodata:0x2140`, table de sauts de 31 opcodes à 0x2040, 16 registres octets sur la pile, succès si reg6 != 0.
2. Opcodes identifiés : push/pop/dup/swap, ld/st reg, inc/dec, `inp` (input[i]), `T2110`/`T20f0` (lecture des tables à 0x2110 et 0x20f0), add/sub/xor/and/or/mul, addi/xori/muli/andi, rol/ror, not, eq, len, chklen, jmp/jz/jnz.
3. Programme désassemblé : longueur 24 attendue ; pour i=0..23, avec prev initial 0x5a :
   `(rol(s[i], (3i+1)&7) ^ T2110[i]) + prev == T20f0[i]`, puis prev = s[i].
4. Inversion : `s[i] = ror(((T20f0[i]-prev)&0xff) ^ T2110[i], (3i+1)&7)` → `REDACTED`.
5. Vérification : `echo 'REDACTED' | ./vmcheck` → `Correct!` / `NCTF{REDACTED}`.

Leurre : `vault_master_key=0xDEADBEEFCAFEBABE` dans .rodata n'est pas utilisé.