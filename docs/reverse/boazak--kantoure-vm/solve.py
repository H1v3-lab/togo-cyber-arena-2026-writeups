#!/usr/bin/env python3
"""Inverse la transformée BNAT et imprime le flag."""

def rotl(v, n):
    n &= 7
    return ((v << n) | (v >> (8 - n))) & 0xFF

def rotr(v, n):
    return rotl(v, 8 - n)

def main():
    prog = open("program.bnat", "rb").read()
    expected = prog[0:0x19]
    key = prog[0x19:0x19 + 0x19]
    inv7 = 183
    password = bytes(
        ((rotr(expected[i], 3) * inv7) & 0xFF) ^ key[i] for i in range(0x19)
    )
    print(password.decode())

if __name__ == "__main__":
    main()
