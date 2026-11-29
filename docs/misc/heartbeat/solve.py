import subprocess
# extract relative frame times from the pcap
out = subprocess.check_output(
    ["tshark","-r","capture.pcap","-T","fields","-e","frame.time_relative"])
t = [float(x) for x in out.split()]
gaps = [t[i+1]-t[i] for i in range(len(t)-1)]
# bimodal: short gap = 0, long gap = 1 (threshold 0.1s)
bits = ['1' if g > 0.1 else '0' for g in gaps]
msg = bytearray()
for i in range(0, len(bits)-7, 8):
    msg.append(int(''.join(bits[i:i+8]), 2))
print(bytes(msg).decode())  # NCTF{REDACTED}