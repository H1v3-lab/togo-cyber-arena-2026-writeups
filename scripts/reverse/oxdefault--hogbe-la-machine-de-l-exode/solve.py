import sys, struct, hashlib
from collections import deque
d=open(sys.argv[1],'rb').read()
W,H,sx,sy,ex,ey=struct.unpack('>6H',d[4:16]); n=d[16]
wp=[struct.unpack('>2H',d[17+4*i:21+4*i]) for i in range(n)]
off=17+4*n; walls=d[off:off+(W*H+7)//8]; g=off+(W*H+7)//8
grid=d[g:g+W*H]; L=struct.unpack('>H',d[g+W*H:g+W*H+2])[0]; ct=d[g+W*H+2:g+W*H+2+L]
DX=[0,1,0,-1]; DY=[-1,0,1,0]
wall=lambda x,y:(walls[(y*W+x)>>3]>>((y*W+x)&7))&1
def step(s,c):
    x,y,dd,k=s
    if c=='M': dd=(dd-1)&3
    elif c=='D': dd=(dd+1)&3
    dd=(grid[y*W+x]+dd)&3
    nx=(x+DX[dd])%W; ny=(y+DY[dd])%H
    if wall(nx,ny): return None
    if (nx,ny) in wp:
        i=wp.index((nx,ny))
        if i==k: k+=1
        elif i>k: return None
    return (nx,ny,dd,k)
start=(sx,sy,0,0); prev={start:None}; q=deque([start])
while q:
    s=q.popleft()
    if s[3]==n and s[:2]==(ex,ey): break
    for c in 'ZMD':
        t=step(s,c)
        if t and t not in prev: prev[t]=(s,c); q.append(t)
mv=''
while prev[s]: s,c=prev[s]; mv=c+mv
s=start; data=struct.pack('>2H',sx,sy)
for c in mv: s=step(s,c); data+=struct.pack('>2H',s[0],s[1])
h=hashlib.sha256(data).digest(); ks=b''; i=0
while len(ks)<L: ks+=hashlib.sha256(b'hogbe\0'+h+struct.pack('>I',i)).digest(); i+=1
print(mv, bytes(a^b for a,b in zip(ct,ks)).decode())
