#!/usr/bin/env python3
"""prefs-vault — déchiffre enc_token des SharedPreferences."""
import hashlib
import base64

PEPPER = b"app_pepper_v2_9c1f"
SALT = b"a1b2c3d4e5f60718"
ENC_B64 = "FYyrkYZ6g38dau6w6V8tNm5PyO/qIJE9/ORSoL4RkIM="

def rc4(key: bytes, data: bytes) -> bytes:
    s = list(range(256))
    j = 0
    for i in range(256):
        j = (j + s[i] + key[i % len(key)]) & 0xFF
        s[i], s[j] = s[j], s[i]
    out = bytearray(len(data))
    i = j = 0
    for k in range(len(data)):
        i = (i + 1) & 0xFF
        j = (j + s[i]) & 0xFF
        s[i], s[j] = s[j], s[i]
        out[k] = data[k] ^ s[(s[i] + s[j]) & 0xFF]
    return bytes(out)

def main() -> None:
    key = hashlib.sha256(PEPPER + SALT).digest()
    enc = base64.b64decode(ENC_B64)
    print(rc4(key, enc).decode())

if __name__ == "__main__":
    main()
