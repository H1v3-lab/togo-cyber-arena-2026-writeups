## artifacts-imds (cloud)

Famille « IMDS » de la plateforme cloud : **même vulnérabilité sur tous les services `*-imds`** (`artifacts`, `backup`, `billing`, `cdn`, `gateway`) ; seule l'instance par équipe change. Chaîne : **SSRF → IMDS → assume-role → lecture d'objet privé**.

**1. SSRF** : la route `GET /fetch?url=` récupère une URL arbitraire sans filtrer l'hôte. On la pointe vers le service de métadonnées de l'instance (`169.254.169.254`).

**2. IMDS → credentials** : lire le rôle attaché
`/fetch?url=http://169.254.169.254/latest/meta-data/iam/security-credentials/backup-role`
→ JSON `{AccessKeyId, SecretAccessKey, Token, ...}`.

**3. Assume-role → objet privé** : le service lit les objets via `GET /objects/<clé>` en présentant le jeton de session du rôle dans l'en-tête `X-Role-Token`. L'objet `flag` n'est servi par aucune route publique mais devient lisible avec ce jeton.

Script générique (toute la famille), joint (`solve.sh`) :

```
./solve.sh http://{host}:{port}
```

Vérification : chaîne jouée manuellement sur plusieurs instances de la famille ; les sorties n'ont pas été conservées (scrollback perdu, instances éteintes). Flag masqué : `NCTF{REDACTED}` — à compléter par l'équipe.
