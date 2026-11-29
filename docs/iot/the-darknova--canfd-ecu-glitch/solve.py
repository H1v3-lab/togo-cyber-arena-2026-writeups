import struct
# ecu_gateway: ELF x86-64, fonction clé @0x1300, table @0x2020
data=open("files/ecu_gateway","rb").read()
TBL=[struct.unpack_from("<Q",data,0x2020+8*i)[0] for i in range(256)]
MASK=(1<<64)-1
C=0xa73f8120bc4d6e19          # constante XOR / init keystream (cle OEM maitresse)
POLY=0xd80000000000000d       # poly LFSR normal (glitche = 0xd, taps tronques)

def T(x):
    for _ in range(16):
        m=(x>>63)&1
        x=((x<<1)&MASK)^(POLY if m else 0)
    for _ in range(2):
        t=(x>>56)&0xff
        x=((x<<8)&MASK)^TBL[t]
    return x

blob=bytes.fromhex("E97CD566C7380A6AC37D162F6B4F6C6095646861CC1BDCEDB90CF1DA37C24C33578449"
                   "05470694C5195CBF85277DC6FD")
blocks=[int.from_bytes(blob[i:i+8],"big") for i in range(0,len(blob),8)]
s=C; out=b""
for b in blocks:
    out+=(b^s).to_bytes(8,"big")
    s=T(s)
print(out.rstrip(b"\x00").decode())
# -> NCTF{REDACTED}
