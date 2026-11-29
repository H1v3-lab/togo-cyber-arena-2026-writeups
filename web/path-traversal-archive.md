## path-traversal-archive (web, 50pts)

### Analyse
- `app.py` fourni : endpoint Flask `GET /download?file=<name>` qui fait `os.path.join(WEBROOT, name)` avec `WEBROOT = "deploy/public"`, puis `send_file(path)`. Aucune normalisation (`os.path.normpath`) ni vérification que le chemin résultant reste sous `WEBROOT` : traversal classique via `../`.
- Pas d'instance live ; on dispose seulement du snapshot `webroot.tar.gz` du répertoire de déploiement complet.

### Exploitation (locale, sur le snapshot)
```bash
tar xzf webroot.tar.gz
find deploy -type f
# deploy/private/service.env   <- hors de deploy/public
# deploy/public/index.html
# deploy/public/robots.txt
# deploy/public/style.css
```
`deploy/private/` est au même niveau que `deploy/public` (le webroot servi), donc accessible via `file=../private/service.env` sur l'endpoint réel (`/download?file=../private/service.env`), exactement comme le `os.path.join` vulnérable le permettrait.

Contenu de `deploy/private/service.env` :
```
# NOT web-accessible. Sits one level above the served ./public directory.
DB_PASSWORD=hunter2-rotate-me
INTERNAL_FLAG=NCTF{REDACTED}
```

### Flag
`NCTF{REDACTED}`

Pas de brute force, pas de fuzzing : simple lecture du fichier hors `webroot` déduit de la source vulnérable et de l'arborescence du snapshot fourni.
