import sys
from z3 import *
d=open(sys.argv[1],'rb').read()
off=0x202d
k=0x5a;prog=[]
for i in range(0x212):
    c=d[off+i]; prog.append(c^k); k=(k*27+c)&0xff
inp=[BitVec('i%d'%i,8) for i in range(16)]
reg=[BitVecVal(0,8)]*64
st=[];pc=1;op=prog[0];conds=[]
while True:
    if op==0x10: pass
    elif op==0x11: break
    elif op==0x12: st.append(BitVecVal(prog[pc],8));pc+=1
    elif op==0x13: st.append(inp[prog[pc]]);pc+=1
    elif op==0x14: st.append(reg[prog[pc]]);pc+=1
    elif op==0x15: reg[prog[pc]]=st.pop();pc+=1
    elif op==0x16: st.pop()
    elif op==0x17: st.append(st[-1])
    elif op==0x18: st[-1],st[-2]=st[-2],st[-1]
    elif op in (0x19,0x1a,0x1b,0x1c,0x1d,0x1e):
        b=st.pop();a=st.pop()
        st.append({0x19:a+b,0x1a:a-b,0x1b:a^b,0x1c:a&b,0x1d:a|b,0x1e:a*b}[op])
    elif op==0x1f: st[-1]=RotateLeft(st[-1],BitVecVal(prog[pc]%8,8));pc+=1
    elif op==0x20: st[-1]=RotateRight(st[-1],BitVecVal(prog[pc]%8,8));pc+=1
    elif op==0x21: reg=[reg[prog[pc+j]] for j in range(16)]+reg[16:];pc+=16
    elif op==0x22: b=st.pop();a=st.pop();conds.append(a==b)
    elif op==0x23: pc=prog[pc]
    else: raise Exception('bad op')
    op=prog[pc];pc+=1
s=Solver();s.add(conds);s.check();m=s.model()
print('NCTF{'+bytes(m[x].as_long() for x in inp).decode()+'}')
