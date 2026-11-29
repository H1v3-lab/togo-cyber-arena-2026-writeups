# fullaccess5 — operation-virement-fantome (forensics / CTI)

**Flag :** `NCTF{REDACTED}` *(format `NCTF{REDACTED}`)*

## Résumé
Analyse d'un e-mail de phishing brut (`virement_urgent.eml`) : on reconstitue la vraie IP émettrice à partir des en-têtes `Received`, puis on pivote sur des plateformes CTI (AbuseIPDB, Shodan/Criminal IP, whois) pour les 8 artefacts.

## Étape 1 — Analyse des en-têtes
- Le mail empile de faux en-têtes pour paraître légitime : `X-Originating-IP`, `X-Forwarded-For`, `X-Sender-IP` = `196.12.50.100` (leurre), et un `Received` forgé au nom de `smtp-out.ecofinance-afrique.com`.
- **La vraie IP** est le **premier saut `Received`** (le plus bas) : `from 205-12-138-91.static.cable.qlnet.ch (91.138.12.205)`.
- Confirmé par l'`Authentication-Results` du MX final : `spf=fail (sender IP is 91.138.12.205)`, `dkim=none`, `dmarc=fail (p=reject)`. Les `spf=pass/dkim=pass` proviennent d'un en-tête `X-Original-Authentication-Results` injecté par l'attaquant (donc non fiable).
- **Q1** expéditeur (`From:`) = adresse de l'expéditeur affiché
- **Q2** IP réelle = `91.138.12.205`

## Étape 2 — CTI sur l'IP 91.138.12.205
whois / ipinfo / Shodan / Criminal IP / AbuseIPDB :
- **Q3** code pays ISO = `CH` (Suisse)
- **Q4** propriétaire (organisation, sans forme juridique ni espace) = `Quickline` (AS15600 Quickline AG)
- **Q5** signalements du **même type (phishing)** à la date du **04/11/2026** : `3` (reports « Phishing email » les 13:26:25, 18:08:30 et 19:00:26 UTC sur AbuseIPDB)
- **Q6** signalement du **04/11/2026 22:06:20** = « Repeated SMTP authentication failures » → catégorie *Brute-Force* → technique MITRE ATT&CK = `T1110`
- **Q7** CVE de criticité **High** (reconnaissance passive, Criminal IP) : l'hôte expose IIS 10.0 et liste 2 CVE → la *High* est `CVE-2007-0087` (l'autre, `CVE-2000-0115`, est *Medium*)

## Étape 3 — Analyse du body HTML
- Le bouton d'action principal (« Valider le virement ») pointe vers un sous-domaine en `.secure-transfer.top`.
- **Q8** domaine de hameçonnage = le host du `href` du bouton HTML
  *(le lien de la partie texte diffère — piège ; c'est bien le bouton HTML qui est demandé)*

## Pièges rencontrés
- Ne pas prendre `196.12.50.100` (leurre présent dans 3 en-têtes).
- `X-Original-Authentication-Results` (pass) est forgé ; seul l'`Authentication-Results` du MX réel compte (fail).
- Q8 = le lien du **bouton HTML**, pas celui de la partie texte.
