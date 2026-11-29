import struct,sys
d=open(sys.argv[1],'rb').read()
magic,key,off,ln=struct.unpack('<IIII',d[0x74c0:0x74d0])
k=struct.pack('<I',key)
print(bytes(b^k[i%4] for i,b in enumerate(d[off:off+ln])).decode())
