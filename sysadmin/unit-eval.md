# unit-eval (sysadmin)

## Objectif
Reconstituer le token exact émis par l'instance systemd activée (`report@.service` + `report.timer`).

## Analyse
1. `report.timer` pointe vers `Unit=report@main.service` → instance `%i` = `main`.
2. `report.service` lance `/usr/local/bin/genreport.sh %i` (non quoté).
3. `genreport.sh` source `report.conf`, puis :
   ```sh
   eval "label=report-$region-$SITE_ID"
   token=$(printf '%s' "$label$BUILD_KEY" | sha256sum | cut -c1-16)
   echo "NCTF{REDACTED}}"
   ```
4. Valeurs de conf : `SITE_ID=kekeli-prod-07`, `BUILD_KEY=dev-build-key-not-secret`.

## Calcul
```sh
region=main
# label = report-main-kekeli-prod-07
printf '%s' 'report-main-kekeli-prod-07dev-build-key-not-secret' | sha256sum | cut -c1-16
# → 4be97a1216f568a4
```

## Flag
`NCTF{REDACTED}`
