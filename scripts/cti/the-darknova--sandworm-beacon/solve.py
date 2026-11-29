import json,sys
D=sys.argv[1]
M=(1<<64)-1
def fnv(s):
    h=0xcbf29ce484222325
    for c in s.encode(): h=((h^c)*0x100000001b3)&M
    return h
def mix(z):
    z=((z^(z>>30))*0xbf58476d1ce4e5b9)&M
    z=((z^(z>>27))*0x94d049bb133111eb)&M
    return z^(z>>31)
rotl=lambda x,k:((x<<k)|(x>>(64-k)))&M
def run(serial,ts,ja4s,payload):
    seed=(((serial<<32)|((ts//3600)&0xffffffff))^fnv(ja4s))&M
    dom="%012x"%(mix((seed+0x9e3779b97f4a7c15)&M)&0xffffffffffff)
    s=[mix((seed+0x9e3779b97f4a7c15*(i+2))&M) for i in range(4)]
    ct=bytes.fromhex(payload); out=bytearray(); r=0
    for i,c in enumerate(ct):
        if i%8==0:
            r=(rotl((s[1]*5)&M,7)*9)&M
            t=(s[1]<<17)&M
            s[2]^=s[0];s[3]^=s[1];s[1]^=s[2];s[0]^=s[3];s[2]^=t;s[3]=rotl(s[3],45)
        out.append(c^((r>>(8*(i%8)))&0xff))
    return dom,bytes(out)
print(run(2026110901,1762964520,'t13d1516h2_8a6148e74550_deadbeefcafe','2926d37d9fdb371b5ae301dada0c7131492ff4b009344d94bf1f1af0af346feb5886048764a6a8069ab9db173458f60f3e'))
