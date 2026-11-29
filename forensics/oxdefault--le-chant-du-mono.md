# Le chant du Mono

1. `capture.pcap` : DNS radio.mono.tg -> 102.67.12.9. Flux TCP :8000 = WAV (PCM 16 bits mono 11025 Hz, 115 s) ; flux :9001 = blob openssl `Salted__` de 192 octets (le coffre).
2. Le WAV est du SSTV mode **Martin 1** (décodé avec colaclanth/sstv) : l'image montre une double cloche, le **gankogui** (ewe).
3. `openssl enc -d -aes-256-cbc -pbkdf2 -in vault.bin -pass pass:gankogui` -> message + flag.

Flag : `NCTF{REDACTED}`