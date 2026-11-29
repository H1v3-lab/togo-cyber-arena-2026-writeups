#!/usr/bin/env python3
"""Solve oxdefault--overheard: airdecap + RSA GCD + TLS RSA decrypt."""
import math, struct, hashlib, subprocess, binascii
from pathlib import Path
from urllib.parse import unquote_plus
from cryptography import x509
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, hmac, serialization
from cryptography.hazmat.primitives.serialization import Encoding, PrivateFormat, NoEncryption
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

DIR = Path(__file__).resolve().parent / "files"
PCAP = DIR / "capture.pcapng"
DEC = DIR / "capture.pcapng-dec"

def ensure_decrypted():
    if not DEC.exists():
        subprocess.check_call(["airdecap-ng", "-e", "CorpNet", "-p", "Pr1nt3r-2024!", str(PCAP)], cwd=DIR)

def load_certs():
    out = {}
    for ip, name in [("10.0.0.2", "mail"), ("10.0.0.1", "console")]:
        hx = subprocess.check_output(["tshark", "-r", str(DEC), "-Y", f"ip.src == {ip} && tls.handshake.type == 11", "-T", "fields", "-e", "tls.handshake.certificate"], text=True).strip().splitlines()[0].replace(":", "")
        der = binascii.unhexlify(hx)
        (DIR / f"{name}.der").write_bytes(der)
        out[name] = x509.load_der_x509_certificate(der, default_backend())
    return out

def recover_keys(certs):
    n1 = certs["mail"].public_key().public_numbers().n
    n2 = certs["console"].public_key().public_numbers().n
    e, p = 65537, math.gcd(n1, n2)
    assert p > 1
    keys = {}
    for name, n in [("mail", n1), ("console", n2)]:
        q = n // p
        d = pow(e, -1, (p - 1) * (q - 1))
        key = rsa.RSAPrivateNumbers(p=p, q=q, d=d, dmp1=d % (p - 1), dmq1=d % (q - 1), iqmp=pow(q, -1, p), public_numbers=rsa.RSAPublicNumbers(e, n)).private_key(default_backend())
        (DIR / f"{name}.key").write_bytes(key.private_bytes(Encoding.PEM, PrivateFormat.TraditionalOpenSSL, NoEncryption()))
        keys[name] = key
    return keys

def parse_pcap_tcp(path):
    data = path.read_bytes()
    off, pkts = 24, []
    while off + 16 <= len(data):
        _, _, incl, _ = struct.unpack_from("<IIII", data, off); off += 16
        frame = data[off:off + incl]; off += incl
        if struct.unpack(">H", frame[12:14])[0] != 0x0800: continue
        ip = frame[14:]; ihl = (ip[0] & 0xF) * 4
        if ip[9] != 6: continue
        src = ".".join(map(str, ip[12:16])); dst = ".".join(map(str, ip[16:20]))
        tcp = ip[ihl:]; sport, dport = struct.unpack(">HH", tcp[:4]); seq = struct.unpack(">I", tcp[4:8])[0]
        doff = (tcp[12] >> 4) * 4
        pkts.append((src, sport, dst, dport, seq, tcp[doff:]))
    return pkts

def reassemble(pkts, src, sport, dst, dport):
    chunks = sorted((seq, pl) for s, sp, d, dp, seq, pl in pkts if (s, sp, d, dp) == (src, sport, dst, dport) and pl)
    seen, out = set(), b""
    for seq, pl in chunks:
        if seq in seen: continue
        seen.add(seq); out += pl
    return out

def parse_records(buf):
    recs, i = [], 0
    while i + 5 <= len(buf):
        t, length = buf[i], struct.unpack(">H", buf[i+3:i+5])[0]
        body = buf[i+5:i+5+length]
        if len(body) < length: break
        recs.append((t, body)); i += 5 + length
    return recs

def extract_hs(recs):
    data = b"".join(b for t, b in recs if t == 22)
    msgs, i = [], 0
    while i + 4 <= len(data):
        mtype, mlen = data[i], int.from_bytes(data[i+1:i+4], "big")
        body = data[i+4:i+4+mlen]
        if len(body) < mlen: break
        msgs.append((mtype, body, data[i:i+4+mlen])); i += 4 + mlen
    return msgs

def has_ext(body, is_client, etype):
    i = 2 + 32; i += 1 + body[i]
    if is_client:
        cs_len = int.from_bytes(body[i:i+2], "big"); i += 2 + cs_len; i += 1 + body[i]
    else:
        i += 3
    if i >= len(body): return False
    ext_len = int.from_bytes(body[i:i+2], "big"); i += 2; end = i + ext_len
    while i + 4 <= end:
        et = int.from_bytes(body[i:i+2], "big"); el = int.from_bytes(body[i+2:i+4], "big"); i += 4
        if et == etype: return True
        i += el
    return False

def prf(secret, label, seed, length):
    def p_hash(secret, seed, length):
        out, A = b"", seed
        while len(out) < length:
            h = hmac.HMAC(secret, hashes.SHA256()); h.update(A); A = h.finalize()
            h = hmac.HMAC(secret, hashes.SHA256()); h.update(A + seed); out += h.finalize()
        return out[:length]
    return p_hash(secret, label + seed, length)

def decrypt_cbc(key, ciphertext, etm):
    iv, rest = ciphertext[:16], ciphertext[16:]
    dec = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
    if etm:
        pt_pad = dec.update(rest[:-20]) + dec.finalize()
        return pt_pad[:-(pt_pad[-1] + 1)]
    pt = dec.update(rest) + dec.finalize()
    return pt[:-(pt[-1] + 1)][:-20]

def main():
    ensure_decrypted()
    keys = recover_keys(load_certs())
    pkts = parse_pcap_tcp(DEC)
    c2s = reassemble(pkts, "10.0.0.42", 51022, "10.0.0.1", 443)
    c_recs = parse_records(c2s)
    c_hs, s_hs = extract_hs(c_recs), extract_hs(parse_records(reassemble(pkts, "10.0.0.1", 443, "10.0.0.42", 51022)))
    ch = next(m for m in c_hs if m[0] == 1)
    sh = next(m for m in s_hs if m[0] == 2)
    cert = next(m for m in s_hs if m[0] == 11)
    shd = next(m for m in s_hs if m[0] == 14)
    cke = next(m for m in c_hs if m[0] == 16)
    pms = keys["console"].decrypt(cke[1][2:2+int.from_bytes(cke[1][:2], "big")], padding.PKCS1v15())
    ems = has_ext(ch[1], True, 0x17) and has_ext(sh[1], False, 0x17)
    etm = has_ext(ch[1], True, 0x16) and has_ext(sh[1], False, 0x16)
    blob = ch[2] + sh[2] + cert[2] + shd[2] + cke[2]
    master = prf(pms, b"extended master secret", hashlib.sha256(blob).digest(), 48) if ems else prf(pms, b"master secret", ch[1][2:34] + sh[1][2:34], 48)
    cw_key = prf(master, b"key expansion", sh[1][2:34] + ch[1][2:34], 72)[40:56]
    after = False
    for t, b in c_recs:
        if t == 20: after = True; continue
        if after and t == 23:
            body = decrypt_cbc(cw_key, b, etm).decode().split("\r\n\r\n", 1)[1]
            for part in body.split("&"):
                if part.startswith("content="):
                    print(unquote_plus(part[8:]).split("\n")[-1])

if __name__ == "__main__":
    main()
