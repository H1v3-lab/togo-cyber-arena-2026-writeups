# OUI OU NON 1 — misc (facile)

## Énoncé
« Un fichier secret réside sur ce serveur. Il contient un flag. Tu ne peux pas le lire directement — mais tu peux le deviner. »

## Reconnaissance
Instance live : `https://qiqf3j5mw54eeojk.t.ctf.tg/`. Page « OUI OU NON 1 » avec un champ de saisie cumulatif et l'indice *« Avance lettre par lettre jusqu'à la vérité »*.

Le JS `/static/js/main.js` révèle l'API :
- `POST /check` body `{"guess":"..."}` → `{"result":"oui|non|win","progress":N,"flag":...}`
- `GET /hint` → longueur 30, format `NCTF{REDACTED}` (aucun hint plateforme).

## Vulnérabilité : oracle de préfixe
Tests manuels :
- `N` → oui, progress 1
- `X` → non, progress 0
- `NCTF{REDACTED}"}` →
```json
{"result":"win","flag":"NCTF{REDACTED}","message":"VICTOIRE ! Tu as trouvé le flag complet !"}
```
Le serveur normalise lui-même le hex en minuscules.

## Flag
`NCTF{REDACTED}`