# voir /home/sxy/data/work/arena.ctf.tg/reverse/synthvm/solve/ (vm.py + solve.py + g.gdb)
import vm
exp=[]
pc=0x41c8
for i in range(42):
    op,d,s,a,pc=vm.decode(pc)
    op,d,s,e,pc=vm.decode(pc)
    op,d,s,_,pc=vm.decode(pc)
    exp.append(e)
flag=bytearray(b'A'*42)
for i in range(42):
    for c in range(32,127):
        flag[i]=c
        mem,R=vm.run(bytes(flag),stop=0x41c8)
        if mem[R[14]+i]==exp[i]: break
print(flag)
