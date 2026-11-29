## ret2csu-ish — SOLVED — `NCTF{REDACTED}`

### Binaire
`chall` : x86-64 statique, no-PIE, no-canary. `vuln()` : `read(0, rsp+0x10, 0x200)` dans buffer 64 o → overflow. Retour à `rsp+0x68` → **88 o de padding**.

### Transform par connexion
Bannière `landing key: 0xKK` ; `stack[i] = (input[i] + K) mod 256`. Pré-image : `envoyé = (cible - K) mod 256` sur TOUT le payload.

### Gadgets
- csu_pop 0x401960 (`pop rbx;rbp;r12;r13;r14;r15;ret`)
- marshal_regs 0x401970 (`mov rdi,r13; mov rsi,r14; mov rdx,r15; ret`)
- syscall_ret 0x401980 ; pop rax 0x4282eb ; `mov [rdi],rdx;ret` 0x4595f3
- Pas de `/bin/sh` dans le binaire → écrit dans `.bss scratch` 0x4acb20.

### Chaîne
1. csu_pop(r13=scratch, r15="/bin/sh\0") → marshal → `mov [rdi],rdx` : pose "/bin/sh" dans scratch.
2. csu_pop(r13=scratch, r14=0, r15=0) → marshal → pop rax=59 → syscall : `execve("/bin/sh",0,0)`.

### Remote
Instance per-team **TLS** `iiiatph56pvf7o7z.t.ctf.tg:1337`. Résolveur local KO → résolu via DoH Cloudflare → 13.37.197.230, connexion par IP + SNI. Un seul `read()` côté serveur : envoyer la chaîne, attendre ~0,8 s, puis les commandes shell.

### Flag
Shell obtenu. `entrypoint.sh` : `FLAG="$(python3 /app/flag.py)"`, `CHALLENGE_SECRET` injecté, écrit aussi dans `/tmp/flag.txt`. `/proc/1/environ` → `FLAG=NCTF{REDACTED}` (= `NCTF{REDACTED}`).

Écartés : décoy `NCTF{REDACTED}` (admin_panel non appelé) ; fallback dev `NCTF{REDACTED}` (notre execve passe envp=NULL, flag.py sans env → fallback).

**FLAG = `NCTF{REDACTED}`**

Script complet : voir `solve.py` joint à la soumission.