## boazak--niamtougou-fmt (pwn, format string) — RÉSOLU

Flag : **`NCTF{REDACTED}`**

### Binaire
`niamtougou` : ELF64 PIE, lié **musl**, `debug_info`, non strippé.

### Chaîne de vulnérabilité
`main()` lit `/flag.txt` via `fgets` dans un buffer de pile (`rbp-0x50`), puis appelle `vuln()` qui exécute **`printf(buf)`** sur l'entrée utilisateur (5 itérations, `read` de 0x9f octets). Le flag reste sur la pile de `main` pendant `vuln` -> on le fuit par la format string avec des `%p` séquentiels (pas de `%s` : octets bruts).

### Offset
Au `call printf`, `rsp = M-0x130` (M = rbp de main) -> 6e vararg = `[M-0x130]`. Buffer flag `M-0x50` = +0xe0 = 28 qwords -> **34e vararg**.

### Accès (instance SSL)
`ncat --ssl wpylncglp2a3k6oy.t.ctf.tg 1337`. PoW à la connexion :
`SHA256(nonce_bytes || solution_bytes).hex()[:4] == '0000'`, solution = 8 octets (hex), ~65k essais.

### Fuite
Payload `"%p|"*45` -> varargs 34-37 (little-endian) :
`3039377b4654434e 3331623161303565 3764313364343861 000a7d3564663666`
= `NCTF{REDACTED}`.

Décoy à ignorer (embarqué dans le binaire) : `NCTF{REDACTED}`.

Script d'exploit complet : voir `solve.py` attaché à la soumission du flag.