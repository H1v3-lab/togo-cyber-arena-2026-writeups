## uart-capture — décodage UART d'un analyseur logique

**Catégorie :** hardware / signal decoding

**Fichier :** `capture.csv` (colonnes `time_ns, d0_uart, d1_refclk`, échantillonnage 1 µs).

**Analyse :** décodage **UART 8N1, LSB-first** sur la ligne `d0`. La largeur de bit = plus petite longueur de run = 8 échantillons = 8 µs → **125 000 bauds**. (`d1_refclk`, période 6, est un leurre.)

**Résolution :**
1. Échantillonner `d0` au milieu de chaque bit (période 8 µs).
2. Pour chaque trame : start bit (0), 8 bits données LSB-first, stop bit (1).
3. Assembler les octets → flag.

**Flag :** `NCTF{REDACTED}`