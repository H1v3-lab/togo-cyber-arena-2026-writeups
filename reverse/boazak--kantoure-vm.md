# boazak--kantoure-vm

## Résumé
VM custom BNAT (`vm.py`) + programme `program.bnat` (256 octets). Le programme lit 25 octets, les transforme, et compare au blob chiffré en tête de mémoire. Inverser la transformée donne le flag.

## Analyse
- Point d'entrée `ENTRY_POINT = 0x78`.
- Boucle d'entrée : 0x19 (25) octets → `mem[0x32..]`.
- `CALL 0xcc` : pour chaque octet `i` :
  - `t = input[i] ^ mem[0x19+i]`
  - `t = (t * 7) & 0xFF`
  - `t = ROTL(t, 3)`
  - stocké en `mem[0x4b+i]`
- Comparaison avec `mem[0x00..0x18]` ; égalité → `BNAT_OK!`.

## Inversion
`ROTL(_,3)` ↔ `ROTR(_,3)` ; inverse de `*7` mod 256 = `*183`.

```python
password[i] = ((ROTR(expected[i], 3) * 183) & 0xFF) ^ key[i]
```

Résultat : `NCTF{REDACTED}`

## Vérification
```bash
echo -n 'NCTF{REDACTED}' | python3 files/vm.py files/program.bnat
# BNAT_OK!
```
