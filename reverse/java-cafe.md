# java-cafe

1. `javap -c -p -constants Vault.class` : constantes `B = "JCIiJxgLEAg1Aw8VUAIJAQ8+HxI8EwMEDgAUDQYc"` et `K = "javacafe"`.
2. `unlock()` décode B en base64 puis fait `out[i] = b[i] ^ K[i % len(K)]`.
3. `main` compare `args[0].equals(new String(unlock()))` → affiche `[+] correct`.
4. Reproduction en Python → `NCTF{REDACTED}`.