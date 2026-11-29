# bytecode-yeye (reverse)

`challenge.py` transforme chaque octet : `x = rol8(c ^ MASK[i], ROT[i])` puis compare à `TARGET[i]` (même hex dans `output.txt`).

Inverse : `c = ror8(TARGET[i], ROT[i]) ^ MASK[i]`.

Résultat : `NCTF{REDACTED}`