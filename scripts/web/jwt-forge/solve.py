import hashlib
JWT_SECRET = "c0nsole-rot4tion-signing-key-2026"
SEALED_FLAG_HEX = ("ad13d8e88f418fea96615aa96b1396d1a1277d5564d68dc263f23aca"
    "9a7e80a1a43b0af3378389b0539a210931da8a460496")
def _keystream(key, n):
    out=b""; c=0
    while len(out)<n:
        out+=hashlib.sha256(key+c.to_bytes(4,"big")).digest(); c+=1
    return out[:n]
ct=bytes.fromhex(SEALED_FLAG_HEX)
key=hashlib.sha256(JWT_SECRET.encode()+b"|ops-seal").digest()
ks=_keystream(key,len(ct))
print(bytes(a^b for a,b in zip(ct,ks)).decode())
