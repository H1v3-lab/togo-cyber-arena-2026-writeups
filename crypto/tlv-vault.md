# tlv-vault

1. En-tête : `VLT1`, version (1 o), rec_count (u16 LE), checksum = somme(octets 0..6) & 0xFF.
2. Enregistrements : type + count (nombre d'entrées). KEY 0x4B : entrées (pos, octet) de 2 o ; META 0x4D : 2×u16 (longueur, offset depuis EOF) ; SALT 0x53 : 1 o/entrée (ignoré).
3. Clé réelle : `key[pos] = stored ^ version` (trié par position).
4. Ciphertext = `d[len-off : len-off+L]`, XOR à clé répétée.
5. vault_05 → `NCTF{REDACTED}` ; les autres vaults donnent des textes leurres.