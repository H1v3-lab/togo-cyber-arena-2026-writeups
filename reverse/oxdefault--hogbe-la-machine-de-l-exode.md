# hogbe — la machine de l'exode (reverse)

1. **Dépaquetage** : `hogbe` est packé UPX, mais la signature du trailer a été remplacée par `EWE!`. On remplace `EWE!` par `UPX!`, puis `upx -d` fonctionne.
2. **Format de `anyigba.dat`** (en big-endian) : magic `HGBE`, W=13, H=13, départ (9,11), arrivée (0,9), n=5 points de passage (7,0),(6,8),(9,1),(0,2),(9,3), puis un bitmap de murs de W*H bits, une grille de W*H octets de rotation (0..3), une longueur L=56 sur 16 bits et le chiffré.
3. **Machine** : chaque lettre (la casse est ignorée) est un geste : `M` tourne la direction de -1, `D` de +1, `Z` la garde. On applique ensuite `dir = (grille[case_courante] + dir) & 3` et on avance d'une case avec DX=[0,1,0,-1], DY=[-1,0,1,0] (le plateau est torique). Toucher un mur fait échouer la marche. Il faut visiter les points de passage dans l'ordre 0..4 et finir sur la case d'arrivée.
4. **Déchiffrement** : on calcule `h = SHA256(positions)`, où positions = départ + chaque case visitée, en x,y sur 16 bits BE. Le flux de clé est la concaténation des blocs `SHA256("hogbe\0" + h + ctr_BE32)`, XORé avec le chiffré.
5. Un BFS sur l'état (x,y,dir,étape) donne un unique plus court chemin de 42 gestes : `MMDDDZDZZDDDMMZDDMZDMZMMZZZZZZZMMZDDDZMMZM`. Le binaire affiche alors le flag.

Flag : `NCTF{REDACTED}`