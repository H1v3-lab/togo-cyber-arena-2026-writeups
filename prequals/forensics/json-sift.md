## json-sift — filtrage JSON type jq

**Catégorie :** forensics / data

**Fichier :** `telemetry.json` (5000 enregistrements).

**Résolution :**
1. Filtrer les enregistrements où `active == true` **et** `tag == "delta"`.
2. Trier par `seq` croissant.
3. Concaténer le champ `ch` de chaque enregistrement retenu.

Équivalent jq :
```
jq -r '[.[] | select(.active==true and .tag=="delta")] | sort_by(.seq) | map(.ch) | join("")' telemetry.json
```

**Flag :** `NCTF{REDACTED}`