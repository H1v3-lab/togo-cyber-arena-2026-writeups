import json
from sympy.ntheory.modular import crt
from sympy import integer_nthroot

with open("output.txt") as f:
    d = json.load(f)

e = d["e"]
ns = [x["n"] for x in d["data"]]
cs = [x["c"] for x in d["data"]]

M, _ = crt(ns, cs)
m, exact = integer_nthroot(int(M), e)
print("exact:", exact)
mb = m.to_bytes((m.bit_length()+7)//8, "big")
print(mb)
