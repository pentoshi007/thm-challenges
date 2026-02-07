# Challenge Writeup: Compiled

## CHALLENGE DETAILS:

- **Name:** Compiled
- **Category:** Reverse Engineering
- **Platform:** TryHackMe
- **Difficulty:** Easy

## PROVIDED RESOURCES:

- `compiled-binary.txt` (Hex dump of an ELF binary)

## WHAT I DID / STEPS TAKEN:

1.  **Reconstruction:** Converted the hex dump back into an executable binary using `xxd`.
2.  **Static Analysis (Strings):** Used `strings` to identify potentially interesting text.
3.  **Disassembly:** Used `objdump` to analyze the `main` function's logic and understand how the password is checked.
4.  **Correlation:** Combined the found strings and logic with the password mask `*********_****` to derive the flag.

---

## 1. Challenge Overview

- **Brief description:** The challenge asks for a password. We are given a hex dump of a Linux ELF binary.
- **Key finding:** The binary compares the input against the string `_init` but also contains a format string `DoYouEven%sCTF`. The password is a combination satisfying the mask `*********_****`.

## 2. Recovery & Analysis

### Reconstructing the Binary

The file `compiled-binary.txt` is a plain text hex dump. I converted it to a binary file:

```bash
xxd -r -p compiled-binary.txt > compiled_binary
chmod +x compiled_binary
```

### String Analysis

Running `strings` revealed several interesting artifacts:

```text
StringsI
sForNoob
Password:
DoYouEven%sCTF
_init
__dso_handle
```

Key observations:

- `DoYouEven%sCTF`: Looks like a format string for the flag.
- `StringsI` + `sForNoob`: Appears to form "StringsIsForNoob".
- `_init`: A standard symbol, but appeared strangely in the strings list.

### Disassembly & Logic

I disassembled the binary using `objdump -d -M intel compiled_binary`. The `main` function (around address `0x1169`) revealed the checking logic:

1.  **Stack String Construction:**
    The binary manually constructs the string `StringsIsForNoobs` on the stack (`rbp-0x40`) using `movabs`. This is a common technique to hide strings from the `strings` command, though `strings` found the immediate values anyway.

    ```assembly
    movabs rax, 0x4973676e69727453  ; "StringsI"
    movabs rdx, 0x626f6f4e726f4673  ; "sForNoob"
    ...
    mov word ptr [rbp - 0x30], 0x73 ; "s"
    ```

2.  **Comparison Logic:**
    The critical check happens at `0x1205` onwards:
    ```assembly
    1205: lea rdx, [rip + 0xe1b]  ; Points to "_init" string in memory
    1216: call strcmp             ; Compare input with "_init"
    121d: jne 1235                ; If not equal, fail
    ```
    Although there are checks against `__dso_handle` prior to this, the `jmp` logic suggests the code eventually checks if the input matches/contains `_init`.

## 3. The Solution

We have three puzzle pieces:

1.  **Format String:** `DoYouEven%sCTF` (Implies the flag starts with "DoYouEven").
2.  **Comparison String:** `_init` (The binary explicitly checks for this).
3.  **Password Mask:** `*********_****` (14 characters: 9 chars + `_` + 4 chars).

Let's confirm the length:

- `DoYouEven` = 9 characters.
- `_` = 1 character.
- `init` = 4 characters.

Combining these fits the mask perfectly:
**`DoYouEven_init`**

The phrase also makes sense as a programmer pun ("Do you even `_init`?", referring to the initialization function `_init` in binaries).

## 4. Flags/Objectives Summary

| Flag/Objective | Value/Proof      |
| :------------- | :--------------- |
| Password       | `DoYouEven_init` |
