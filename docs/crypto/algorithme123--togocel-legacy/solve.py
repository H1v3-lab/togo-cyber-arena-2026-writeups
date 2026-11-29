#!/usr/bin/env python3
"""Togocel Legacy — MD5 length extension against MD5(key||payload) posing as HMAC-MD5.
Usage: solve.py <host> <port> [--ssl]. Needs tools/md5_le.py (pure-python MD5 length extension)."""
import base64, re, socket, ssl, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "tools"))
from md5_le import md5_length_extension

KEY_LEN, APPEND, PROMPT = 16, b"|escalate=ops", b"promo> "
b64d = lambda s: base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
b64e = lambda d: base64.urlsafe_b64encode(d).rstrip(b"=").decode()

def recv_until(s, marker=PROMPT, limit=65536):
    buf = b""
    while marker not in buf and len(buf) < limit:
        c = s.recv(4096)
        if not c: break
        buf += c
    return buf

def solve(host, port, use_ssl):
    raw = socket.create_connection((host, port), timeout=10)
    s = ssl._create_unverified_context().wrap_socket(raw, server_hostname=host) if use_ssl else raw
    with s:
        recv_until(s)
        s.sendall(b"ISSUE partner\n")
        text = recv_until(s).decode("utf-8", "replace")
        payload = re.search(r"PAYLOAD:\s*\n(.+)", text).group(1).strip().encode()
        code = re.search(r"CODE:\s*\n(\S+)", text).group(1).strip()
        tag = b64d(code)[-16:]
        fm, ft = md5_length_extension(payload, tag, KEY_LEN, APPEND)
        s.sendall(b"VERIFY " + b64e(fm + ft).encode() + b"\n")
        rtext = recv_until(s).decode("utf-8", "replace")
        return re.search(r"(NCTF\{[^}]+\})", rtext).group(1)

if __name__ == "__main__":
    print(solve(sys.argv[1], int(sys.argv[2]), "--ssl" in sys.argv))