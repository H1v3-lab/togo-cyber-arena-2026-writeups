#!/usr/bin/env python3
"""boazak--yeye — length extension sur SHA256(secret || data).
Usage: python3 solve_yeye.py http://<instance-host>:<port>
Adapter le parsing de /challenge (noms des champs data/mac) au format reel.
"""
import struct, sys, hashlib, httpx

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://INSTANCE").rstrip("/")

_K = [
    0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
    0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
    0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
    0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
    0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
    0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
    0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2,
]
_rotr = lambda x, n: ((x >> n) | (x << (32 - n))) & 0xffffffff

def _compress(state, block):
    w = list(struct.unpack(">16L", block))
    for i in range(16, 64):
        s0 = _rotr(w[i-15],7) ^ _rotr(w[i-15],18) ^ (w[i-15] >> 3)
        s1 = _rotr(w[i-2],17) ^ _rotr(w[i-2],19) ^ (w[i-2] >> 10)
        w.append((w[i-16] + s0 + w[i-7] + s1) & 0xffffffff)
    a,b,c,d,e,f,g,h = state
    for i in range(64):
        S1 = _rotr(e,6) ^ _rotr(e,11) ^ _rotr(e,25)
        ch = (e & f) ^ (~e & g)
        t1 = (h + S1 + ch + _K[i] + w[i]) & 0xffffffff
        S0 = _rotr(a,2) ^ _rotr(a,13) ^ _rotr(a,22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (S0 + maj) & 0xffffffff
        h,g,f,e,d,c,b,a = g,f,e,(d+t1)&0xffffffff,c,b,a,(t1+t2)&0xffffffff
    return [(x+y) & 0xffffffff for x, y in zip(state, (a,b,c,d,e,f,g,h))]

def _pad(msg_len_bytes):
    return b"\x80" + b"\x00" * ((56 - (msg_len_bytes + 1) % 64) % 64) + struct.pack(">Q", msg_len_bytes * 8)

def extend(orig_mac_hex, orig_total_len, append: bytes):
    """orig_total_len = len(secret) + len(data). Renvoie (suffixe_a_ajouter_a_data, nouveau_mac_hex)."""
    state = list(struct.unpack(">8L", bytes.fromhex(orig_mac_hex)))
    glue = _pad(orig_total_len)                       # padding deja absorbe par le serveur
    absorbed = orig_total_len + len(glue)             # octets deja hashes (secret+data+glue)
    tail = append + _pad(absorbed + len(append))
    for i in range(0, len(tail), 64):
        state = _compress(state, tail[i:i+64])
    new_mac = b"".join(struct.pack(">L", x) for x in state).hex()
    return glue + append, new_mac

# --- auto-test contre hashlib avant d'attaquer ---
def _selftest():
    secret, data, append = b"S" * 11, b"user=guest&amount=1", b"&user=admin"
    mac = hashlib.sha256(secret + data).hexdigest()
    suffix, new_mac = extend(mac, len(secret) + len(data), append)
    assert hashlib.sha256(secret + data + suffix).hexdigest() == new_mac
    print("[*] self-test OK")
_selftest()

# --- attaque ---
orig = httpx.get(BASE + "/challenge")
print("[*] /challenge:", orig.status_code, orig.text[:200])
# Adapter ces deux lignes au format reel de /challenge :
j = orig.json()
data = bytes.fromhex(j["data"]) if all(c in "0123456789abcdef" for c in j.get("data","x")) else j["data"].encode()
mac  = j["mac"]

append = b"&user=admin"
for secret_len in range(1, 65):
    suffix, new_mac = extend(mac, secret_len + len(data), append)
    forged = data + suffix
    r = httpx.get(BASE + "/pay", params={"msg": forged.hex(), "mac": new_mac})  # msg EN HEX
    if r.status_code == 200:
        print(f"[+] len(secret)={secret_len}\n{r.text}")
        break
    print(f"    len={secret_len}: {r.status_code}")
