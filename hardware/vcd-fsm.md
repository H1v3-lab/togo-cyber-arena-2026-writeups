# vcd-fsm (hardware #109)

## Résumé

Parser `trace.vcd`, ignorer le bus `noise`, lire chaque valeur successive de `dout[7:0]` (hors dumpvars initial), convertir en ASCII → flag.

## Détail

Signaux VCD :
| Ident | Signal |
|-------|--------|
| `!` | clk |
| `"` | state[3:0] |
| `#` | dout[7:0] |
| `$` | noise[7:0] |

Sur chaque front montant (`1!`), la FSM Moore met à jour `state` et émet un octet sur `dout`. Les changements de `noise` sur fronts descendants sont du leurre.

```python
vals = []
for line in open("files/trace.vcd"):
    line = line.strip()
    if line.startswith("b") and line.endswith("#"):
        vals.append(int(line[1:-2].strip(), 2))
print("".join(chr(b) for b in vals[1:]))
```

## Flag

`NCTF{REDACTED}`
