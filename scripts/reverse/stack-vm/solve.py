t=bytes.fromhex('f2fef25c12e5734b7ae2787e24c37dbb9c')
rol=lambda x,n:((x<<n)|(x>>(8-n)))&255
ror=lambda x,n:((x>>n)|(x<<(8-n)))&255
k=bytes(((ror(((rol(c,2)+7)&255)^i,3)-0x11)&255)^0x3d for i,c in enumerate(t))
print(k)
