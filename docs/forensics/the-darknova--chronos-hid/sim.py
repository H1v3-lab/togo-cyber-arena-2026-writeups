#!/usr/bin/env python3
# tshark -r chronos-hid.pcapng -Y usb -T fields -e frame.number -e frame.time_relative -e usb.src -e usb.capdata > hid.tsv
# python3 -I sim.py hid.tsv
import sys
KMAP = {
    0x04:('a','A'),0x05:('b','B'),0x06:('c','C'),0x07:('d','D'),0x08:('e','E'),
    0x09:('f','F'),0x0a:('g','G'),0x0b:('h','H'),0x0c:('i','I'),0x0d:('j','J'),
    0x0e:('k','K'),0x0f:('l','L'),0x10:('m','M'),0x11:('n','N'),0x12:('o','O'),
    0x13:('p','P'),0x14:('q','Q'),0x15:('r','R'),0x16:('s','S'),0x17:('t','T'),
    0x18:('u','U'),0x19:('v','V'),0x1a:('w','W'),0x1b:('x','X'),0x1c:('y','Y'),
    0x1d:('z','Z'),
    0x1e:('1','!'),0x1f:('2','@'),0x20:('3','#'),0x21:('4','$'),0x22:('5','%'),
    0x23:('6','^'),0x24:('7','&'),0x25:('8','*'),0x26:('9','('),0x27:('0',')'),
    0x2d:('-','_'),0x2e:('=','+'),0x2f:('[','{'),0x30:(']','}'),
    0x31:('\\','|'),0x33:(';',':'),0x34:("'",'"'),0x35:('`','~'),
    0x36:(',','<'),0x37:('.','>'),0x38:('/','?'),0x2c:(' ',' '),
}
LETTERS=set(range(0x04,0x1e))
class Win:
    def __init__(self): self.buf=[]; self.cur=0
    def ins(self,c): self.buf.insert(self.cur,c); self.cur+=1
    def left(self):
        if self.cur>0: self.cur-=1
    def right(self):
        if self.cur<len(self.buf): self.cur+=1
    def home(self): self.cur=0
    def end(self): self.cur=len(self.buf)
    def bs(self):
        if self.cur>0: del self.buf[self.cur-1]; self.cur-=1
    def dele(self):
        if self.cur<len(self.buf): del self.buf[self.cur]
    def __str__(self): return ''.join(self.buf)
rows=[]
with open(sys.argv[1]) as f:
    for line in f:
        p=line.rstrip('\n').split('\t')
        if len(p)<4 or not p[3]: continue
        b=bytes.fromhex(p[3]); mod=b[0]; key=b[2]
        if key==0: continue
        rows.append((p[2],mod,key))
windows={0:Win(),1:Win()}; active,other=0,1; caps=False
for src,mod,key in rows:
    if src!='1.2.1': continue            # 1.3.2 = leurre (DECOY/NOISE)
    shift=bool(mod&0x22); alt=bool(mod&0x44)
    if key==0x2b and alt: active,other=other,active; continue  # Alt+Tab
    if key==0x39: caps=not caps; continue                      # Verr.Maj
    w=windows[active]
    if   key==0x2a: w.bs()
    elif key==0x4c: w.dele()
    elif key==0x4f: w.right()
    elif key==0x50: w.left()
    elif key==0x4a: w.home()
    elif key==0x4d: w.end()
    elif key in (0x28,0x2b): pass
    elif key in KMAP:
        lo,hi=KMAP[key]
        up=(shift ^ caps) if key in LETTERS else shift
        w.ins(hi if up else lo)
print("WINDOW 0 (leurre):", windows[0])
print("WINDOW 1 (flag)  :", windows[1])
