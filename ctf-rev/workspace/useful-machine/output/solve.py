#!/usr/bin/env python3
# Solver for useful-machine (custom VM challenge)
# Flag format: Alpaca{[\x20-\x7E]+}

data = open("/home/kali/ctf-agent/ctf-rev/workspace/useful-machine/program", "rb").read()

# Each character block (27 bytes):
# READ, ADD mem[1]+mem[3], LOAD XOR_KEY, XOR, COPY state, LOAD ADD_KEY, ADD, NOT, MUL
# Condition: (new_state + ADD_KEY) % 256 == 0
# where new_state = (char + state) ^ XOR_KEY

pairs = []
ip = 3  # skip initial LOAD mem[0], 1

while ip + 26 < len(data):
    if data[ip] != 0x00: break
    ip += 3
    if data[ip] != 0x03: break
    ip += 3
    if data[ip] != 0x01: break
    xor_key = data[ip+2]
    ip += 3
    if data[ip] != 0x05: break
    ip += 3
    if data[ip] != 0x02: break
    ip += 3
    if data[ip] != 0x01: break
    add_key = data[ip+2]
    ip += 3
    if data[ip] != 0x03: break
    ip += 3
    if data[ip] != 0x06: break
    ip += 3
    if data[ip] != 0x04: break
    ip += 3
    pairs.append((xor_key, add_key))

flag = []
state = 0
for xk, ak in pairs:
    new_state = (-ak) % 256
    char = ((new_state ^ xk) - state) % 256
    flag.append(chr(char))
    state = new_state

print("".join(flag))
