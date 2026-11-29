# thierry8petstar--doublepeel (misc) — CTF national / pré-qualification

> Fichier du challenge : `Good_Luck.jpg`. (La V2, `doublepeelv2`, utilise `Bonne_chance.jpg`.)

**Résumé** : stégano « à deux couches » (« double peel »). L'image montre un **clavier** dont
les touches mises en évidence donnent le jeu de caractères servant à casser d'abord la
passphrase steghide, puis le mot de passe du ZIP interne.

## Analyse

`Good_Luck.jpg` est une photo de clavier. Les touches enfoncées / éclairées composent le
**jeu de caractères** du challenge : `1 2 3 7 9` + `q a z x p l m` (avec Shift pour obtenir
les symboles au-dessus des chiffres). Ce charset n'est pas une wordlist générique (type
rockyou) : il est dérivé de l'image elle-même — c'est le cœur du challenge.

L'image embarque un flux steghide, lui-même contenant une archive, elle-même protégée :
deux « épluchages » successifs, d'où *doublepeel*.

## Exploitation

**Couche 1 — steghide.** On génère une wordlist à partir du charset clavier et on la passe
à `stegseek` :

```
# wl.txt = toutes les combinaisons issues du charset clavier (12379 qazxplm + Shift)
stegseek Good_Luck.jpg wl.txt
# [i] Found passphrase: "qp1#&9"
# -> extrait : saxon.zip
```

Passphrase trouvée : **`qp1#&9`** → fichier embarqué **`saxon.zip`**.

**Couche 2 — ZIP interne.** `saxon.zip` contient `flag.txt`, mais l'archive est
**protégée par mot de passe**. On la casse avec le même alphabet clavier (la couche interne
utilise une majuscule en plus, d'où une passe de brute-force dédiée) :

```
zip2john saxon.zip > hash.txt
# john avec un masque / une wordlist bâtis sur le même charset clavier
john --mask='?l?l?l?l?l?u' hash.txt        # (exemple : alphabet clavier + 1 majuscule)
unzip -P <mot_de_passe_trouvé> saxon.zip   # -> flag.txt
```

`flag.txt` contient le flag.

## Flag

`NCTF{REDACTED}` (flag réel obtenu lors du solve, masqué ici).

> Lien avec la V2 : `doublepeelv2` (hub #128) reprend l'idée mais inverse la logique de
> brute-force — on brute-force directement le flag et on le teste comme passphrase steghide
> sur `Bonne_chance.jpg`, avec un charset qui **exclut** les caractères du format `N C T F { }`.
