import base64
b = base64.b64decode('JCIiJxgLEAg1Aw8VUAIJAQ8+HxI8EwMEDgAUDQYc')
k = b'javacafe'
print(bytes(c ^ k[i % len(k)] for i, c in enumerate(b)).decode())
