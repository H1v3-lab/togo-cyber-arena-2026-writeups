## stack-vm (reverse)

La clé doit faire 17 caractères. Chaque caractère passe par une mini-VM dont le bytecode est à `.rodata:0x20a8` (`01 3d 02 11 04 03 06 03 07 05 02 ff`). Ce bytecode applique, dans l'ordre : `xor 0x3d`, `add 0x11`, `rol 3`, `xor i` (index du caractère), `sub 7`, `ror 2`. Le résultat est comparé à la table cible située à 0x2090.

En appliquant les opérations inverses dans l'ordre inverse, on obtient la clé `tr4ce_th3_vm_ops!`. Le flag est ensuite déchiffré par `enc[i] ^ key[i%17]` (30 octets à 0x2070).

Vérification : `./chall 'tr4ce_th3_vm_ops!'` affiche `[+] key accepted. flag: NCTF{REDACTED}`.