1. `airdecap-ng -e OfficeWiFi -p 'C0ffee-Br34k-99' capture.pcapng` : déchiffre le WPA2 (handshake présent dans la capture).
2. Dans le trafic déchiffré, des requêtes DNS `N.<hex>.exfil.telemetry-sync.net` (N = numéro de fragment). Concaténées dans l'ordre puis décodées en hex, elles donnent une ligne `CLIENT_RANDOM <random> <master secret>` (keylog TLS NSS).
3. `tshark -r x -o tls.keylog_file:keylog.txt -Y http` : le TLS 1.2 (ECDHE, mais master secret connu) est déchiffré ; le POST /portal/submit contient `note=maintenance+window+approved%0ANCTF{REDACTED}`.

Flag : `NCTF{REDACTED}`