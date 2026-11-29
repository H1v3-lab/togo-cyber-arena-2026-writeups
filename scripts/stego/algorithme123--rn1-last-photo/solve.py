import sys, hashlib, struct, zipfile, io
d = open(sys.argv[1], 'rb').read()
k = hashlib.sha256(b'6.1725|1.2314|RN1').hexdigest()[:12].encode()
j = d.find(b'RN1\x00RN1ENC')
L = struct.unpack('>H', d[j-2:j])[0]
p = d[j+4:j-2+L]          # commence par b'RN1ENC1'
for a in range(12):
    o = bytes(c ^ k[(i+a) % 12] for i, c in enumerate(p[6:]))
    q = o.find(b'PK\x03\x04')
    if 0 <= q < 4:
        z = zipfile.ZipFile(io.BytesIO(o[q:]))
        print(b''.join(z.read(n) for n in ('01.txt', '02.txt', '03.txt')).decode())
        break
