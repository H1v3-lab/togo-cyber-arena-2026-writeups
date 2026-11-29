import tarfile,sys
t=tarfile.open(sys.argv[1])
m=t.getmember('vault/payload.enc')
k=m.pax_headers['darknova.vault.key'].encode()
d=t.extractfile(m).read()
print(bytes(c^k[i%len(k)] for i,c in enumerate(d)).decode())
