import sys,struct,glob
for fn in sorted(glob.glob(sys.argv[1]+'/*.vlt')):
    d=open(fn,'rb').read()
    ver=d[4]; n=struct.unpack('<H',d[5:7])[0]
    p=8; key={}; meta=None
    for _ in range(n):
        t,c=d[p],d[p+1]; p+=2
        if t==0x4B:
            for i in range(c): key[d[p]]=d[p+1]; p+=2
        elif t==0x4D:
            meta=struct.unpack('<'+'H'*c,d[p:p+2*c]); p+=2*c
        elif t==0x53: p+=c
    L,off=meta; ct=d[len(d)-off:len(d)-off+L]
    k=[key[i]^ver for i in range(len(key))]
    print(fn, bytes(c^k[i%len(k)] for i,c in enumerate(ct)))
