## pyc-ghost

1. `vault.pyc` a une magic number non standard : `dis` échoue, mais `marshal.loads(d[16:])` fonctionne. On lit directement les constantes et noms du code object.
2. La docstring indique que DATA = flag[i] ^ keystream[i], le keystream venant d'un LCG.
3. Constantes : SEED=4919, MUL=1103515245, ADD=12345, MASK=2147483647, DATA (32 octets), 16 et 255 pour l'extraction d'octet.
4. `_ks` : `x=(x*MUL+ADD)&MASK`, octet = `(x>>16)&255`.
5. XOR de DATA avec ce keystream donne le flag.

Flag : `NCTF{REDACTED}`