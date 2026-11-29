## the-darknova--chronos-hid — forensics (USB HID)

### Énoncé
Capture USB (`chronos-hid.pcapng`) d'une saisie clavier. Les outils d'extraction automatique de frappes ne renvoient qu'un « brouhaha » mêlé à un « leurre évident ». Il faut reconstruire fidèlement l'état de la session.

### Analyse
```
tshark -r chronos-hid.pcapng -Y usb -T fields -e frame.number -e frame.time_relative -e usb.src -e usb.capdata
```
- **Deux périphériques** : `1.2.1` (192 paquets = vrai clavier) et `1.3.2` (20 paquets = leurre, tape uniquement « DECOY » puis « NOISE »).
- Format capdata 8 octets : `[modifier][00][keycode]...`.

### Le piège
Sur `1.2.1`, certains paquets ont `modifier=0x04` (Left Alt) + `keycode=0x2b` (Tab) → ce ne sont PAS des tabulations mais des **Alt+Tab** : l'opérateur bascule entre **deux fenêtres**. Il faut maintenir un buffer par fenêtre et rejouer les éditions :
- Retour arrière `0x2a`, Suppr `0x4c`
- Flèches `←/→` (`0x50/0x4f`), Début/Fin (`0x4a/0x4d`)
- **Verr.Maj `0x39`** : inverse la casse des lettres (casse effective = Shift XOR CapsLock)

Alt+Tab bascule entre fenêtre 0 et fenêtre 1 (toggle 2 fenêtres).

### Résultat
- **Fenêtre 0** = `NCTF{REDACTED}` → le **leurre** (« fake flag — do not use raw strings »), qui confirme que l'extraction naïve est piégée.
- **Fenêtre 1** = `NCTF{REDACTED}` → **le vrai flag**.

Points clés de reconstruction (fenêtre 1) :
- Verr.Maj ON encadre exactement `ST4T3_M4CH1N3` (tapé avec Shift) → redevient `st4t3_m4ch1n3`.
- `c4rX` + Retour arrière → `c4r`, puis `3ful_`.
- La fin `4tw}` est tapée d'abord, puis 4×`←` et insertion de `tr4ck1ng_` (un `Z` parasite effacé par Suppr) → `...m4ch1n3_tr4ck1ng_4tw}`.

### Flag
`NCTF{REDACTED}`
