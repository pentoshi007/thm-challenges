#!/usr/bin/env python3
"""XOR CTF Solver - Uses THM{ prefix and } suffix to derive key"""

hex_input = input("Paste hex ciphertext: ").strip()
ct = bytes.fromhex(hex_input)

# Key is 5 chars. Use known positions:
# Position 0 = 'T', Position 1 = 'H', Position 2 = 'M', Position 3 = '{'
# Position 39 (last) = '}' which uses key[39 % 5] = key[4]
key = [
    chr(ord('T') ^ ct[0]),   # key[0]
    chr(ord('H') ^ ct[1]),   # key[1]
    chr(ord('M') ^ ct[2]),   # key[2]
    chr(ord('{') ^ ct[3]),   # key[3]
    chr(ord('}') ^ ct[39]),  # key[4] from closing brace
]
key_str = "".join(key)

# Decrypt to get Flag 1
flag1 = "".join(chr(ct[i] ^ ord(key_str[i % 5])) for i in range(len(ct)))

print(f"\n=== FLAG 1: {flag1}")
print(f"=== KEY (for Flag 2): {key_str}")
