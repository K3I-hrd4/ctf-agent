#!/usr/bin/env python3
# Phase 4: Reverse the XOR to recover the flag
#
# From disassembly of main():
#   1204: movabs $0x6b7c666466776b46,%rax
#   120e: mov %rax,-0x3e(%rbp)   <- xor_flag[0..7]
#
#   1212: movabs $0x007a7e6c64726b7c,%rax
#   121c: mov %rax,-0x38(%rbp)   <- xor_flag[6..13]
#
# -0x3e and -0x38 are 6 bytes apart, so part2 starts at offset 6.
# flag_len = 0xd = 13
#
# XOR check: input[i] ^ 7 == xor_flag[i]  =>  flag[i] = xor_flag[i] ^ 7

import struct

part1 = struct.pack('<Q', 0x6b7c666466776b46)  # xor_flag[0..7]
part2 = struct.pack('<Q', 0x007a7e6c64726b7c)  # xor_flag[6..13] (null-terminated)

# Merge: first 6 bytes from part1, then 7 bytes from part2 (total 13)
xor_flag = part1[:6] + part2[:7]

print(f"xor_flag bytes: {list(xor_flag)}")
print(f"xor_flag as string: {xor_flag}")

flag = bytes([b ^ 7 for b in xor_flag])
print(f"flag bytes: {list(flag)}")
print(f"FLAG: {flag.decode()}")
