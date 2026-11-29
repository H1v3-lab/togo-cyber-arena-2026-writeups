# maze-vm (reverse)

- `main` déchiffre `BLOB+0xd` (0x212 octets) dans `prog` : `p[i] = c ^ k ; k = k*27 + c` (k initial 0x5a).
- Entrée : 16 caractères exactement (après suppression de \n/\r).
- VM « threaded » : table de dispatch `tbl` de 256 pointeurs (défaut = Denied). Opcodes :
  0x10 nop, 0x11 halt (succès si aucun échec de cmp), 0x12 push imm, 0x13 push input[imm], 0x14 push reg[imm], 0x15 pop reg[imm],
  0x16 drop, 0x17 dup, 0x18 swap, 0x19 add, 0x1a sub, 0x1b xor, 0x1c and, 0x1d or, 0x1e mul, 0x1f rol imm, 0x20 ror imm,
  0x21 permutation des 16 registres (16 octets imm), 0x22 cmp (pose un drapeau d'échec si différent), 0x23 jmp abs.
- Émulateur symbolique Python + z3 : 306 instructions, 16 comparaisons → solution unique `REDACTED`.
- Vérification : `echo -n REDACTED | ./chall` → `NCTF{REDACTED}`.