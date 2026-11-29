PROGRAM = ([4,2,7,5,3,1,6]*7)[:44]
EXPECTED = [219, 51, 235, 59, 6, 32, 224, 96, 68, 124, 212, 137, 97, 170, 59, 11, 68, 24, 82, 241, 145, 161, 133, 191, 188, 35, 42, 129, 154, 110, 142, 191, 128, 86, 71, 68, 42, 228, 127, 36, 198, 231, 121, 34]
def ror8(x,n):
    n&=7
    return ((x>>n)|(x<<(8-n)))&0xff if n else x
def rol8(x,n): return ror8(x,8-(n&7))
key,acc=0x6D,0xA9;out=b''
for i,t in enumerate(EXPECTED):
    x=(t-acc)&0xff; out+=bytes([ror8(x,PROGRAM[i])^key]); acc=t
    key=rol8((key+0x3d)&0xff,1)
print(out)
