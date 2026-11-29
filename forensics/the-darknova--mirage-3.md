# Mirage-3 — writeup

## Flag
`NCTF{REDACTED}`

## Idée
Comme Mirage-1/2 : le signal utile est de la vidéo dans du RTP au milieu d’un PCAP leurre. Ici deux parts d’un **OTP visuel** (même taille 480×100) : le XOR révèle le flag.

## Démarche
1. `tshark -z io,phs` → gros volume UDP « data » `172.16.54.4` → `1.1.1.1:8080` (~25 Mo) ; reste = HTTP/DNS/TLS/mail leurre.
2. Payloads = RTP (PT 96) + AVI FFV1. Deux SSRC : `0x0003640e` (sport 34567) et `0x0001b207` (sport 48201), 9133 paquets chacun, sans trou de séquence.
3. Strip 12 octets RTP, concat par seq → deux AVI 480×100, 15 fps, 75 trames de bruit BGRA.
4. XOR RGB trame à trame → texte blanc fixe `NCTF{REDACTED}` (leetspeak de « VISUAL OTP SYSTEM MASTER »).

## Impasses inutiles
Ne pas perdre de temps sur HTTP export, DNS/SNI, LSB des flux isolés, ni OCR direct sur le bruit : le flag n’apparaît qu’après XOR des deux parts.
