#!/usr/bin/env python3
"""Oracle de préfixe : /check renvoie result=oui si le guess est un préfixe
exact du flag. On reconstruit le flag caractère par caractère."""
import json, urllib.request, sys, time

URL = "https://qiqf3j5mw54eeojk.t.ctf.tg/check"
CHARSET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_{}-!?." + "abcdefghijklmnopqrstuvwxyz"
LENGTH = 30

def check(guess):
    data = json.dumps({"guess": guess}).encode()
    req = urllib.request.Request(URL, data=data,
                                 headers={"Content-Type": "application/json"})
    for _ in range(5):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read())
        except Exception:
            time.sleep(1)
    raise RuntimeError("network")

flag = "NCTF{"
while len(flag) < LENGTH:
    found = False
    for c in CHARSET:
        cand = flag + c
        res = check(cand)
        if res.get("result") in ("oui", "win"):
            flag = cand
            if res.get("result") == "win":
                print("FLAG:", res.get("flag")); sys.exit(0)
            found = True
            break
    if not found:
        res = check(flag + "}")
        print(res); break
print("Final:", flag)