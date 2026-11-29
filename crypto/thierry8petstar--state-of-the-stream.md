# thierry8petstar -- state-of-the-stream

## Principe
Chiffrement par flot = XOR avec la sortie d'un **xorshift32**. L'état 32 bits est émis en **little-endian** (4 octets), puis mis à jour. Préfixe connu `NCTF{REDACTED}`

## Note hub
`submit_flag` refusé (HTTP 422, regex événement type `NCTF{REDACTED}`) alors que le flag est le plaintext exact. Escalade humaine demandée.
