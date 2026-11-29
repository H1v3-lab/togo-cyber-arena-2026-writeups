# Coupure Sokodé

1. `unzip incident-sokode.zip` → pcap, logs, image USB FAT12.
2. Les logs pointent 10.80.3.12 (tech_backup, COIL_WRITE TRIP, requêtes DNS élevées).
3. `tshark -Y dns -T fields -e dns.qry.name` : `p00.jzbvirt3 … p06.pu .exfil.ppg-lab.tg`.
4. Concaténer les labels dans l'ordre pNN, base32 (majuscules + padding) → `NCTF{REDACTED}`.

Leurres : `NCTF{REDACTED}` (USB) et `NCTF{REDACTED}` (STOR backup.tar vers honeypot FTP).