## oxdefault--pressure (forensics, 500 pts)

### Énoncé
Épisode 2 : le sous-traitant, repéré par la DLP, écrit le secret **à la main** sur une **tablette graphique**. On a capturé le trafic USB du périphérique (`capture.pcap`) pendant l'écriture du flag. Aucun fichier à scanner — il faut reconstituer le tracé.

### Analyse
- `file capture.pcap` → `pcap ... Memory-mapped Linux USB`.
- Extraction des rapports HID interrupt (`usb.transfer_type==0x01`) : **24198 paquets de 8 octets**.
- Décodage de la structure du rapport :
  - **byte0** : état du stylet — `1` = en contact (pression 900-8191), `0` = survol (pression 0)
  - **bytes 1-2** (LE) : X, plage 0-32767
  - **bytes 3-4** (LE) : Y, plage 0-32767
  - **bytes 5-6** (LE) : pression, plage 0-8191
  - **byte7** : toujours 0

### Reconstruction
On ne garde que les **18149 points où le stylet touche** la tablette (`byte0 == 1`) puis on les trace (Y inversé car l'origine tablette est en haut). Les points couvrent X=1456..31227 et Y=2192..3826 → une seule ligne d'écriture manuscrite, directement lisible.

### Flag
```
NCTF{REDACTED}
```
Traduction leet : « la tablette n'oublie rien » — clin d'œil au fait que la tablette enregistre tout le tracé.

### Commandes
```bash
tshark -r capture.pcap -Y "usb.transfer_type==0x01" -T fields -e usb.capdata > hid.txt
# puis plot des points byte0==1 (voir solve script)
```