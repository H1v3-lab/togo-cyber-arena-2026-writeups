import sys,struct
for fn in sys.argv[1:]:
    d=open(fn,'rb').read()
    assert d[:4]==b'AE32'
    nb,vl,st,hck=d[4:8]
    ok=sum(d[:7])%256==hck
    tab=struct.unpack_from('<%dH'%nb,d,8)
    ph=[len(d)-t for t in tab]
    tags=[d[p:p+4] for p in ph]
    key=bytes(d[ph[k%nb]+4+(k//nb)*st] for k in range(vl))
    print(fn,nb,vl,st,ok,tags,key)
