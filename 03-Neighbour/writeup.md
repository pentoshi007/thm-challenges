# Challenge Writeup: Neighbour

## CHALLENGE DETAILS:

- **Name:** Neighbour
- **Category:** Web / IDOR (Insecure Direct Object Reference)
- **Platform:** TryHackMe
- **Difficulty:** Easy

## PROVIDED RESOURCES:

- Target IP: 10.48.184.178
- `info.txt`

## WHAT I DID / STEPS TAKEN:

1.  Inspected the login page source code.
2.  Found hardcoded credentials (`guest:guest`) in an HTML comment.
3.  Logged in and identified an IDOR vulnerability in the URL parameter.
4.  Modified the parameter to access the admin user's profile and retrieve the flag.

---

## 1. Challenge Overview

- **Brief specific description:** The challenge presents a login page for a cloud service "Authentication Anywhere". The goal is to find secrets in another user's profile.
- **Vulnerability:** Insecure Direct Object Reference (IDOR) and Information Disclosure (comments in source code).

## 2. Reconnaissance & Enumeration

- **Initial Access:**
  Navigated to `http://10.48.184.178`. Presented with a standard login form.

- **Source Code Review:**
  Following the hint on the page ("Use the guest account! (Ctrl+U)"), I viewed the page source.

  **Key Finding:**
  Hidden within the HTML comments was a set of credentials:

  ```html
  <p>Don't have an account? Use the guest account! (<code>Ctrl+U</code>)</p>
  <!-- use guest:guest credentials until registration is fixed. "admin" user account is off limits!!!!! -->
  ```

  This reveals:
  - **Username:** `guest`
  - **Password:** `guest`
  - **Target User:** `admin` (mentioned as "off limits")

## 3. Vulnerability Analysis

- **What is IDOR?**
  Insecure Direct Object Reference occurs when an application provides direct access to objects based on user-supplied input. If the application fails to verify that the user is authorized to access the requested object, an attacker can manipulate the input (like a database ID or username in the URL) to access unauthorized data.

- **In this challenge:**
  After logging in, the application directs the user to a profile page where the user identity is tracked solely via a transparent URL parameter: `user=guest`.

## 4. Exploitation

- **Step 1: Login**
  Used the credentials `guest:guest` to log in successfully.

- **Step 2: Analyze the URL**
  The URL on the successful login page was:
  `http://10.48.184.178/profile.php?user=guest`

- **Step 3: Manipulate the Parameter**
  Since the comment mentioned an `admin` user, and the URL parameter clearly controls which profile is shown, I changed the value from `guest` to `admin`:

  **Payload:**
  `http://10.48.184.178/profile.php?user=admin`

- **Result:**
  The server returned the profile page for the 'admin' user, bypassing any authorization checks and revealing the flag.

## 5. Flags/Objectives Summary

| Flag/Objective | Value/Proof    |
| :------------- | :------------- |
| Flag           | `[FLAG_VALUE]` |

## 6. Lessons Learned & Mitigations

- **For Developers:**
  - Never leave sensitive information (like credentials) in code comments, even in "hidden" HTML.
  - Implement proper Access Control Checks. Verifying _who_ is logged in (session-based) is different from verifying _what_ they are allowed to see.
  - Avoid exposing direct object references (like usernames or sequential IDs) in URLs if possible; use indirect references (like random tokens) mapped to the internal object.
