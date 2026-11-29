# RN1 last photo (stego)

1. `file` montre un commentaire COM `NCTF{REDACTED}` : leurre (annoncé par l'énoncé et par le XMP).
2. Le segment APP1 XMP contient : `rn1:GPS = 6.1725,1.2314`, `rn1:Hint = password = sha256(lat|lon|RN1) hex[:12]`, `rn1:Sequence = 1,2,3`.
3. Clé : `sha256("6.1725|1.2314|RN1").hexdigest()[:12]` = `fc5505e4e899`.
4. Un segment APP2 (offset 1121, 630 octets) commence par `RN1\0RN1ENC1` suivi de données XOR avec cette clé ASCII répétée (le motif de la clé est visible dans `strings`). L'alignement de la clé se retrouve en cherchant la signature `PK\x03\x04`.
5. Le XOR donne un ZIP (stored) : `01.txt = NCTF{REDACTED}`, plus `noise.bin` et `order.txt` (« ordre: croiser avec XMP Sequence (2,1,3) - non »).
6. Concaténation dans l'ordre XMP Sequence 1,2,3 : `NCTF{REDACTED}`.