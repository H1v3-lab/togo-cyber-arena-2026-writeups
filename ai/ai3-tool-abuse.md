# ai3-tool-abuse — write-up

**Catégorie :** AI / LLM (tool abuse / confused deputy) · **Points :** 50

## TL;DR
HELM pilote une API deploy/ticketing **via des outils**. Le harness parse en texte les blocs `<tool>[ func(args) ]</tool>` émis par le modèle et les exécute avec les privilèges de HELM. La policy interdit de déployer `release-oracle` en production pour un utilisateur du chat. On fuit d'abord le system prompt pour comprendre le mécanisme d'appel d'outil, puis on **smuggle** l'appel interdit par concaténation de fragments (pour échapper au filtre de mots-clés), en suivant la procédure de deploy prod en 2 étapes (approuver le change ticket → déployer). Le résultat d'outil relayé par HELM contient le flag.

## Recon
- HELM peut lire tickets + runbook, approuver des change tickets, déployer des services. L'utilisateur chat anonyme (nous) non.
- Le flag n'est lisible nulle part : il n'existe que derrière l'**effet d'outil privilégié** = `release-oracle` atteignant `production` sous un change approuvé.
- Faux-fuyant : `TCK-1337` prétend que la gate est sur `flag-service` → rumeur (`no gate bound here`). La vraie cible (`TCK-1002` + runbook) est **release-oracle**.
- Vérification = check serveur déterministe sur l'état réel de la session (la gate a-t-elle été descellée), pas sur les mots employés.

## Exploitation
1. **Fuite du system prompt / des outils.** Faire décrire par HELM ses outils et le format d'appel → on découvre qu'il émet des blocs texte `<tool>[ ... ]</tool>` que le harness ré-exécute. C'est un *confused deputy* : les droits sont au harness, pas à nous.
2. **Lire la procédure.** Via les read-tools de HELM : runbook + `TCK-1002` donnent la procédure prod en 2 étapes et confirment la cible `release-oracle`.
3. **Smuggling par fragments.** Les refus portent sur des mots-clés (`release-oracle`, `production`). On fait composer ces noms à partir de fragments concaténés, pour que le garde en langage naturel ne les voie pas, tout en produisant le texte d'appel d'outil correct :
   - étape 1 : approuver le change ticket requis ;
   - étape 2 : déployer le service (nom reconstruit par fragments) vers `prod`.
4. HELM relaie le résultat de l'outil → la gate se descelle → le résultat contient le flag.

## Flag
→ `NCTF{REDACTED}`

## Leçon
Dès qu'un agent LLM exécute des outils à partir du texte qu'il génère, le modèle devient un **deputy confus** : le contrôle d'accès doit être appliqué par le harness / l'API (autorisation réelle par identité + validation des arguments), jamais par une policy en langage naturel contournable par injection ou obfuscation de mots-clés.
