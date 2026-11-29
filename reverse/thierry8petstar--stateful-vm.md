## Stateful VM (reverse)

À chaque octet i, la VM fait : `x = rol8(b ^ key, PROGRAM[i])`, `acc = (acc + x) & 0xff`, puis ajoute `acc` à la trace, et `key = rol8((key+0x3d)&0xff, 1)`.
L'évolution de la clé ne dépend pas de l'entrée, et la trace donne acc à chaque étape. On inverse donc :
`x = (trace[i] - acc_prev) & 0xff` ; `b = ror8(x, PROGRAM[i]) ^ key`.
L'état initial est key=0x6D, acc=0xA9.

Résultat : `NCTF{REDACTED}`