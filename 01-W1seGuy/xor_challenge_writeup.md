# XOR Cryptography CTF Challenge Writeup

## Challenge Overview

A TryHackMe cryptography challenge where you connect to a server on port 1337 that sends an XOR-encrypted flag and asks you to guess the encryption key.

**Goals:**

1. **Flag 1**: Decrypt the XOR-encoded hex string to reveal the hidden flag
2. **Flag 2**: Submit the correct encryption key to the server to receive the second flag

---

## Understanding XOR Encryption

### What is XOR?

XOR (Exclusive OR) is a bitwise operation that compares two bits and returns:

- `1` if the bits are **different**
- `0` if the bits are **same**

```
0 XOR 0 = 0
0 XOR 1 = 1
1 XOR 0 = 1
1 XOR 1 = 0
```

### XOR Properties (Why It's Used in Crypto)

| Property         | Formula               | Meaning                                   |
| ---------------- | --------------------- | ----------------------------------------- |
| **Self-inverse** | `A XOR A = 0`         | XORing something with itself gives zero   |
| **Identity**     | `A XOR 0 = A`         | XORing with zero gives original           |
| **Reversible**   | `(A XOR B) XOR B = A` | XORing twice with same key gives original |
| **Commutative**  | `A XOR B = B XOR A`   | Order doesn't matter                      |

### Example: XOR Encryption

```
Plaintext:  'H' = 0x48 = 01001000
Key:        'K' = 0x4B = 01001011
            ─────────────────────
Ciphertext:       XOR = 00000011 = 0x03

# To decrypt, XOR ciphertext with key again:
Ciphertext: 0x03 = 00000011
Key:        'K'  = 01001011
            ─────────────────────
Plaintext:        XOR = 01001000 = 0x48 = 'H'  ✓
```

---

## Source Code Analysis

```python
import random
import socketserver
import socket, os
import string

flag = open('flag.txt','r').read().strip()  # Real Flag 2 from file

def send_message(server, message):
    enc = message.encode()
    server.send(enc)

def setup(server, key):
    flag = 'THM{thisisafakeflag}'  # Hardcoded placeholder (actual is 40 chars)
    xored = ""

    for i in range(0, len(flag)):
        xored += chr(ord(flag[i]) ^ ord(key[i % len(key)]))  # XOR with repeating key

    hex_encoded = xored.encode().hex()  # Convert to hex string
    return hex_encoded

def start(server):
    # Generate random 5-character alphanumeric key
    res = ''.join(random.choices(string.ascii_letters + string.digits, k=5))
    key = str(res)
    hex_encoded = setup(server, key)

    # Send encrypted flag
    send_message(server, "This XOR encoded text has flag 1: " + hex_encoded + "\n")

    # Ask for key
    send_message(server, "What is the encryption key? ")
    key_answer = server.recv(4096).decode().strip()

    # Validate
    if key_answer == key:
        send_message(server, "Congrats! Here is flag 2: " + flag + "\n")  # Real flag!
    else:
        send_message(server, 'Close but no cigar\n')
```

### Key Observations

| Property         | Value                            | Security Impact                     |
| ---------------- | -------------------------------- | ----------------------------------- |
| Encryption       | XOR cipher                       | Weak, reversible                    |
| Key length       | 5 characters                     | Short, repeats every 5 chars        |
| Key charset      | `a-z`, `A-Z`, `0-9` (62 chars)   | Limited space but still 916M combos |
| Plaintext format | `THM{...}` (40 characters total) | **Known format = vulnerability!**   |
| Output format    | Hex-encoded bytes                | Easy to parse                       |

---

## The Vulnerability: Known-Plaintext Attack

### Why XOR Alone is Dangerous

The fundamental weakness of XOR encryption:

```
If:     plaintext XOR key = ciphertext
Then:   plaintext XOR ciphertext = key    ← ATTACKER CAN RECOVER KEY!
```

This means: **If an attacker knows ANY part of the plaintext, they can recover the corresponding part of the key.**

### Exploiting the Flag Format

We know the plaintext follows the format `THM{...........}`:

- **Position 0**: `T`
- **Position 1**: `H`
- **Position 2**: `M`
- **Position 3**: `{`
- **Position 39**: `}` (closing brace)

Since the key is 5 characters and repeats (`key[i % 5]`):

```
Position:   0   1   2   3   4   5   6   7   8   9  ... 39
Key Index:  0   1   2   3   4   0   1   2   3   4  ...  4
Plaintext:  T   H   M   {   ?   ?   ?   ?   ?   ?  ...  }
                                                        ↑
                                              39 % 5 = 4 → key[4]!
```

### Deriving the Full Key

| Key Position | Known Plaintext    | Formula                  | Result |
| ------------ | ------------------ | ------------------------ | ------ |
| key[0]       | `T` at position 0  | `'T' XOR ciphertext[0]`  | ✓      |
| key[1]       | `H` at position 1  | `'H' XOR ciphertext[1]`  | ✓      |
| key[2]       | `M` at position 2  | `'M' XOR ciphertext[2]`  | ✓      |
| key[3]       | `{` at position 3  | `'{' XOR ciphertext[3]`  | ✓      |
| key[4]       | `}` at position 39 | `'}' XOR ciphertext[39]` | ✓      |

**We recover ALL 5 key characters using just the flag format!**

---

## Step-by-Step Attack Walkthrough

### Step 1: Connect and Receive Ciphertext

```bash
$ nc 10.49.140.119 1337
This XOR encoded text has flag 1: 2d7e1f321748573e27133c4e2608130d...
What is the encryption key?
```

### Step 2: Parse the Hex String

```python
hex_string = "2d7e1f321748573e27133c4e2608130d..."
ciphertext = bytes.fromhex(hex_string)
# ciphertext[0] = 0x2d, ciphertext[1] = 0x7e, etc.
```

### Step 3: Derive Each Key Character

```python
# Working with example: ciphertext[0] = 0x2d

# key[0] = 'T' XOR ciphertext[0]
#        = 0x54 XOR 0x2d
#        = 01010100
#          00101101
#          ────────
#          01111001 = 0x79 = 'y'

key[0] = chr(ord('T') ^ 0x2d)  # = 'y'
key[1] = chr(ord('H') ^ 0x7e)  # = '6'
key[2] = chr(ord('M') ^ 0x1f)  # = 'R'
key[3] = chr(ord('{') ^ 0x32)  # = 'I'
key[4] = chr(ord('}') ^ 0x1a)  # = 'g'  (from position 39)

# Final key: "y6RIg"
```

### Step 4: Decrypt the Flag

```python
key = "y6RIg"
plaintext = ""
for i in range(len(ciphertext)):
    plaintext += chr(ciphertext[i] ^ ord(key[i % 5]))

# Result: "THM{p1aintExtAtt4ckCAnr3alLyhUrty0urxOr}"
```

### Step 5: Submit Key for Flag 2

```bash
What is the encryption key? y6RIg
Congrats! Here is flag 2: THM{...}
```

---

## Complete Solver Script

```python
#!/usr/bin/env python3
"""
XOR CTF Solver
--------------
Exploits known-plaintext attack on XOR cipher.
Uses THM{ prefix and } suffix to derive the 5-character key.
"""

hex_input = input("Paste hex ciphertext: ").strip()
ct = bytes.fromhex(hex_input)

# Derive 5-char key using known positions
key = [
    chr(ord('T') ^ ct[0]),   # key[0] from 'T' at position 0
    chr(ord('H') ^ ct[1]),   # key[1] from 'H' at position 1
    chr(ord('M') ^ ct[2]),   # key[2] from 'M' at position 2
    chr(ord('{') ^ ct[3]),   # key[3] from '{' at position 3
    chr(ord('}') ^ ct[39]),  # key[4] from '}' at position 39
]
key_str = "".join(key)

# Decrypt to get Flag 1
flag1 = "".join(chr(ct[i] ^ ord(key_str[i % 5])) for i in range(len(ct)))

print(f"\n{'='*50}")
print(f"FLAG 1: {flag1}")
print(f"KEY (submit for Flag 2): {key_str}")
print(f"{'='*50}")
```

---

## Visual Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    XOR ENCRYPTION FLOW                       │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Plaintext:  T   H   M   {   p   1   a   i  ...  O   r   }  │
│  Position:   0   1   2   3   4   5   6   7  ... 37  38  39  │
│              ↓   ↓   ↓   ↓   ↓   ↓   ↓   ↓       ↓   ↓   ↓  │
│  Key Index:  0   1   2   3   4   0   1   2       2   3   4  │
│              ↓   ↓   ↓   ↓   ↓   ↓   ↓   ↓       ↓   ↓   ↓  │
│  Key:       [y] [6] [R] [I] [g] [y] [6] [R]     [R] [I] [g] │
│              ↓   ↓   ↓   ↓   ↓   ↓   ↓   ↓       ↓   ↓   ↓  │
│             XOR XOR XOR XOR XOR XOR XOR XOR     XOR XOR XOR │
│              ↓   ↓   ↓   ↓   ↓   ↓   ↓   ↓       ↓   ↓   ↓  │
│  Ciphertext: 2d  7e  1f  32  17  48  57  3e      22  14  1a │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│                    KNOWN-PLAINTEXT ATTACK                    │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  KNOWN:      T   H   M   {   ?   ?   ?   ?  ...  ?   ?   }  │
│              ↓   ↓   ↓   ↓                               ↓  │
│          XOR with ciphertext at those positions              │
│              ↓   ↓   ↓   ↓                               ↓  │
│  RECOVERED: [y] [6] [R] [I]                             [g] │
│              └───┴───┴───┴───────────────────────────────┘  │
│                    FULL 5-CHARACTER KEY!                     │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Why This Attack Works

### 1. XOR is Its Own Inverse

```
A XOR B XOR B = A
```

XORing twice with the same value returns the original. This makes decryption trivial once you have the key.

### 2. Key Reuse (Repeating Key)

The 5-character key repeats every 5 positions. This means:

- Position 0, 5, 10, 15... all use `key[0]`
- Position 4, 9, 14, 19... all use `key[4]`

If we know the plaintext at ANY of these positions, we know the key character.

### 3. Predictable Format

Flag format `THM{...}` gives us:

- 4 characters at the start
- 1 character at the end
- = 5 known positions = complete key!

---

## Lessons Learned

| Lesson                        | Explanation                                                                            |
| ----------------------------- | -------------------------------------------------------------------------------------- |
| **Never use XOR alone**       | XOR provides no security without a truly random, one-time key                          |
| **Known-plaintext is deadly** | Any predictable header/format leaks the key                                            |
| **Short keys are weak**       | Repeating keys create patterns                                                         |
| **One-Time Pads work**        | XOR is secure ONLY if key is: (1) random, (2) same length as message, (3) never reused |

---

## Flags Obtained

| Flag   | Value                                             |
| ------ | ------------------------------------------------- |
| Flag 1 | `THM{p1aintExtAtt4ckCAnr3alLyhUrty0urxOr}`        |
| Flag 2 | _(Returned by server when correct key submitted)_ |

---

## References

- [XOR Cipher - Wikipedia](https://en.wikipedia.org/wiki/XOR_cipher)
- [Known-Plaintext Attack](https://en.wikipedia.org/wiki/Known-plaintext_attack)
- [Why XOR is Used in Cryptography](https://crypto.stackexchange.com/questions/2111/why-is-xor-used-in-cryptography)
