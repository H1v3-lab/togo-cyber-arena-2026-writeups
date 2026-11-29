# boazak--akodesewa-shield (mobile, 500 pts) — RÉSOLU

Flag : `NCTF{REDACTED}`

## Reconnaissance
APK minuscule (1452 o) :
- `classes.dex` → classe `ShieldDecryptor` : `decrypt3Layers`, `layer1_xor`, `layer2_add`, `layer3_swap` + base64 `YWtvZGVzZXdhLXNoaWVsZC1rZXk=` = `akodesewa-shield-key`.
- `lib/arm64-v8a/libakodesewa.so` (ELF aarch64 stripped, 840 o). **`.text` entièrement en NOPs (`1f 20 03 d5`)** → aucune logique native, algorithme à déduire.

## `.rodata` (TLV : magic 4 o + payload + padding)
| magic | payload | rôle |
|-------|---------|------|
| `55667788` | `8e378d90` | leurre |
| `99aabbcc` | `481eb078ad2b27a2` | leurre |
| `aabbccdd` | `c521fb35` | clé XOR (layer1) |
| `11223344` | `99beadce3548d1df` | clé ADD (layer2) |
| `fffefdfc` | len 0x1c + `4202c5143f881693a32053e17e8857fda32d075db216993ea87d5461` | ciphertext (28 o) |

Clé base64 = leurre également.

## Algorithme
Chiffrement : `layer1_xor(C)` → `layer2_add(D)` → `layer3_swap` (échange des nibbles de chaque octet).
Déchiffrement : `swap_nibbles` → `sub(D)` → `xor(C)`.

## Solve
```python
ct = bytes.fromhex("4202c5143f881693a32053e17e8857fda32d075db216993ea87d5461")
C  = bytes.fromhex("c521fb35"); D = bytes.fromhex("99beadce3548d1df")
swapnib = lambda d: bytes(((x<<4)|(x>>4))&0xff for x in d)
sub = lambda d,k: bytes((b-k[i%len(k)])&0xff for i,b in enumerate(d))
xor = lambda d,k: bytes(b^k[i%len(k)] for i,b in enumerate(d))
print(xor(sub(swapnib(ct), D), C).decode())  # NCTF{REDACTED}
```
Round-trip vérifié (ré-chiffrement = ciphertext d'origine).