# Sandworm Beacon

## Reverse de `beacon_implant`
- `--fallback` : TXT base64 `eXRjcU...` XOR 0x37 → `NCTF{REDACTED}` (leurre « sinkhole/honeypot/fake »).
- `--decrypt <soa_serial> <timestamp> <ja4s> <hex>` :
  - seed = ((serial << 32) | (ts / 3600)) XOR FNV-1a64(ja4s)
  - domaine DGA = `%012lx` de (splitmix64(seed) & 0xffffffffffff) + `.cdn-edge-telemetry.org`
  - 4 sorties splitmix64 suivantes = état xoshiro256** ; keystream 8 octets/tour, XOR avec le payload.
- Constantes : JA4S attendu `t13d1516h2_8a6148e74550_deadbeefcafe`, serveur SOA `ntp-core.veles-grid.internal`.

## Corrélation
- SOA de `ntp-core` dans passive_dns (serial quotidien ; à ts=1762964520 → `2026110901`).
- Le seul flux avec JA4S `...deadbeefcafe` est le flow 173, SNI `798965a932e2.cdn-edge-telemetry.org` = domaine DGA recalculé.
- Déchiffrement du doh_payload → `NCTF{REDACTED}`.
