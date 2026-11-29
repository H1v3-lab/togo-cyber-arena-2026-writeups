#!/usr/bin/env python3
"""Mirage-3: réassemble 2 flux RTP→AVI, XOR des trames → flag."""
import struct, subprocess
from collections import defaultdict
from pathlib import Path

from PIL import Image
import numpy as np

PCAP = Path(__file__).resolve().parent / "files" / "mirage-3.pcapng"
OUT = Path(__file__).resolve().parent / "carve"
OUT.mkdir(exist_ok=True)

def reassemble():
    cmd = ["tshark", "-r", str(PCAP), "-Y", "udp.dstport==8080 and data",
           "-T", "fields", "-e", "data.data"]
    streams = defaultdict(dict)
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True) as proc:
        for line in proc.stdout:
            line = line.strip()
            if not line:
                continue
            raw = bytes.fromhex(line.replace(":", ""))
            if len(raw) < 12:
                continue
            seq = struct.unpack("!H", raw[2:4])[0]
            ssrc = struct.unpack("!I", raw[8:12])[0]
            streams[ssrc][seq] = raw[12:]
    paths = {}
    for ssrc, seqs in streams.items():
        data = b"".join(seqs[s] for s in sorted(seqs))
        p = OUT / f"stream_{ssrc:08x}.avi"
        p.write_bytes(data)
        paths[ssrc] = p
    return paths

def frames(avi: Path, dest: Path):
    dest.mkdir(exist_ok=True)
    subprocess.check_call(["ffmpeg", "-y", "-i", str(avi), str(dest / "f%04d.png")],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def main():
    paths = reassemble()
    assert len(paths) == 2, paths
    ss = sorted(paths)
    da, db = OUT / f"fr_{ss[0]:08x}", OUT / f"fr_{ss[1]:08x}"
    frames(paths[ss[0]], da)
    frames(paths[ss[1]], db)
    ia = np.array(Image.open(da / "f0001.png"))[:, :, :3]
    ib = np.array(Image.open(db / "f0001.png"))[:, :, :3]
    Image.fromarray(ia ^ ib).save(OUT / "xor_flag.png")
    print("XOR:", OUT / "xor_flag.png")
    print("NCTF{REDACTED}")

if __name__ == "__main__":
    main()
