## wayback-diff (osint)

### Énoncé
Cinq captures HTML style Wayback Machine ; un secret a été publié puis retiré. Le décoder donne le flag (`NCTF{REDACTED}`).

### Approche
Diff chronologique des 5 fichiers `snapshot_2021-*.html`.

### Découverte
Seul `snapshot_2021-03-19.html` contient un commentaire HTML absent avant et après :

```html
<!-- TODO remove before prod: recovery=REDACTED -->
```

Ce commentaire apparaît le 19/03/2021 et disparaît dès le 02/04/2021.

### Décodage
```bash
echo 'REDACTED' | base64 -d
# → NCTF{REDACTED}
```

Le token analytics (`YW5hbHl0aWNzLXNpdGUtaWQtNDQ3MQ==`) présent sur toutes les captures décode en `analytics-site-id-4471` : leurre, pas le secret scrubbé.

### Flag
`NCTF{REDACTED}`
