import json,hashlib,sys
d=json.load(open(sys.argv[1]))
p=int(d["P"],16);q=int(d["Q"],16);g=d["G"];h=d["H"];Y=int(d["public_key_Y"],16)
a,b=d["proofs"][0],d["proofs"][2]
f=lambda k,P:int(P[k],16)
dc=(f("c",a)-f("c",b))%q
x1=(f("s1",a)-f("s1",b))*pow(dc,-1,q)%q
x2=(f("s2",a)-f("s2",b))*pow(dc,-1,q)%q
assert pow(g,x1,p)*pow(h,x2,p)%p==Y
ct=bytes.fromhex(d["encrypted_flag"])
out=bytearray(hashlib.sha256(f"{x1}:{x2}:zk_master".encode()).digest())
while len(out)<len(ct): out.extend(hashlib.sha256(out).digest())
print(bytes(x^y for x,y in zip(ct,out)))
