#!/usr/bin/env python3
# DFA v2 : (ligne, valeur) de faute choisi PAR PAIRE. Dépend de solve_dfa.py (même dossier) pour le modèle AES.
import importlib.util, itertools, sys
spec = importlib.util.spec_from_file_location(
    's', '/home/sxy/data/work/arena.ctf.tg/crypto/boazak--sokode-crypto/solve_dfa.py')
s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
pairs = s.parse_pairs()

def pair_tuples(p):
    col = p['col']
    poss = [r + 4 * ((col - r) % 4) for r in range(4)]
    out = set()
    for fr in range(4):
        for e in range(1, 256):
            sets = []
            for r in range(4):
                d = s.gmul(s.MIX[r][fr], e)
                pos = poss[r]
                ks = {k for k in range(256) if s.INV[p['ct'][pos] ^ k] ^ s.INV[p['ctf'][pos] ^ k] == d}
                if not ks:
                    break
                sets.append(ks)
            else:
                for tup in itertools.product(*[sorted(x) for x in sets]):
                    out.add((fr, e, tup))
    return poss, out

colsol = {}
for col in range(4):
    group = [p for p in pairs if p['col'] == col]
    inter = None
    for p in group:
        poss, tset = pair_tuples(p)
        vals = {t for (_, _, t) in tset}
        inter = vals if inter is None else (inter & vals)
    colsol[col] = (poss, inter)
k10 = [None] * 16
for col, (poss, inter) in colsol.items():
    tup = next(iter(inter))
    for r in range(4):
        k10[poss[r]] = tup[r]
k10 = bytes(k10)
master = s.inv_key_expand_from_k10(k10)
print('K10 =', k10.hex())
print('MASTER =', master.hex())
print('normal ok all pairs:', all(s.encrypt(p['pt'], master) == p['ct'] for p in pairs))
