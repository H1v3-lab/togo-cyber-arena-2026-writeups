import base64
d=base64.b64decode('FBkOHCEtKGsuaQVuMmluPgU2aj0FNmluMSkFajY+BShqLSc=')
print(bytes(c^0x5a for c in d).decode())
