#!/usr/bin/env python3
"""Extract ASCII flag from FSM dout bus in trace.vcd."""
from pathlib import Path

vcd = Path(__file__).resolve().parent / "files" / "trace.vcd"
vals = []
for line in vcd.read_text().splitlines():
    line = line.strip()
    if line.startswith("b") and line.endswith("#"):
        vals.append(int(line[1:-2].strip(), 2))
flag = "".join(chr(b) for b in vals[1:])
assert flag.startswith("NCTF{") and flag.endswith("}"), flag
print(flag)
