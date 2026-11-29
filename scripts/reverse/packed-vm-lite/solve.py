A=bytes.fromhex('0b4aeda038630c19d8acd9020606f4eedbe5e478577072b8')  # 0x20f0
B=bytes.fromhex('5d022fc8f99eb36c153ac7e081a67b140df2dfb8694e231c')  # 0x2110
ror=lambda x,n:((x>>n)|(x<<(8-n)))&0xff if n else x
p=0x5a;s=''
for i in range(24):
    c=ror(((A[i]-p)&0xff)^B[i],(3*i+1)&7); s+=chr(c); p=c
print('NCTF{'+s+'}')
