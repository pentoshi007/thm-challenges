# Challenge Writeup: MD2PDF

## CHALLENGE DETAILS:

- **Name:** MD2PDF
- **Category:** Web / SSRF (Server-Side Request Forgery)
- **Platform:** TryHackMe
- **Difficulty:** Easy

## PROVIDED RESOURCES:

- Target IP: Assigned on machine start
- `info.txt`

## WHAT I DID / STEPS TAKEN:

1. Performed initial reconnaissance with nmap to identify open ports.
2. Discovered web interface for Markdown to PDF conversion.
3. Performed directory brute-forcing and found `/admin` endpoint (403 Forbidden).
4. Identified that the PDF renderer accepts HTML and executes it server-side.
5. Crafted an iframe injection payload to perform SSRF and access the restricted `/admin` page from localhost.
6. Retrieved the flag from the generated PDF.

---

## 1. Challenge Overview

- **Brief specific description:** The challenge presents a Markdown to PDF conversion utility. The goal is to bypass access restrictions to an admin panel and retrieve a flag.
- **Vulnerability:** Server-Side Request Forgery (SSRF) via HTML/iframe injection in the Markdown to PDF converter.

## 2. Reconnaissance & Enumeration

- **Initial Access:**
  Connected to the target machine and started reconnaissance.

- **Nmap Scan:**
  Performed an nmap scan to identify open ports.
  
  ```bash
  nmap <target_ip>
  ```

  **Key Findings:**
  - Port 80: Web service
  - Port 5000: Web service (same application)

- **Web Application Discovery:**
  Navigated to `http://<target_ip>/` and discovered a minimal web interface with:
  - A text input area for Markdown input
  - A submit button to generate a PDF
  - Clean interface with no obvious vulnerabilities in the frontend

- **Directory Brute-forcing:**
  Used gobuster to enumerate directories:
  
  ```bash
  gobuster dir -u http://<target_ip> -w /usr/share/wordlists/dirb/common.txt
  ```

  **Key Discovery:**
  - Found `/admin` endpoint
  - Attempting to access `/admin` directly returns: **403 Forbidden**
  - Error message indicates: "Only accessible from 127.0.0.1"

## 3. Vulnerability Analysis

- **What is SSRF?**
  Server-Side Request Forgery (SSRF) is a vulnerability that allows an attacker to make the server perform requests on behalf of the attacker. By manipulating input, the attacker can force the server to access restricted resources or internal services that would otherwise be inaccessible from the external network.

- **Why is this application vulnerable?**
  The application uses `wkhtmltopdf` (a common HTML-to-PDF rendering engine) to convert user-supplied Markdown into PDF documents. Critically:
  - The application accepts and renders **raw HTML** within Markdown
  - The PDF renderer executes the HTML **server-side** on the server itself (localhost)
  - No validation restricts what URLs or resources the HTML can reference
  - Localhost-only resources become accessible when the server fetches them

- **In this challenge:**
  - The `/admin` endpoint is protected by an IP whitelist (only `127.0.0.1`)
  - When we inject HTML into the Markdown input, the server renders it
  - By embedding an iframe or img tag pointing to `localhost:5000/admin`, the server fetches this resource for PDF generation
  - This bypasses the IP-based access control

## 4. Exploitation

- **Step 1: Analyze the Markdown Input Handling**
  Test basic Markdown:
  ```
  **bold text**
  # Heading 1
  ```
  Confirmed that Markdown is being converted to PDF correctly.

- **Step 2: Test HTML Injection**
  Test if raw HTML is processed:
  ```html
  <h1>Test HTML</h1>
  ```
  Result: HTML tags are rendered in the PDF. The application accepts HTML!

- **Step 3: Craft the SSRF Payload**
  Since the `/admin` endpoint is restricted to localhost, craft an iframe injection:
  ```html
  <iframe src="http://127.0.0.1:5000/admin"></iframe>
  ```

- **Step 4: Submit the Payload**
  1. Navigate to the web application
  2. Paste the iframe payload into the Markdown input box
  3. Click the submit button to generate the PDF
  4. Download and open the generated PDF

- **Step 5: Extract the Flag**
  The PDF will display the contents of the `/admin` page rendered within the iframe, including the flag.

  **Result:**
  The flag becomes visible in the PDF output, successfully bypassing the access restriction.

## 5. Flags/Objectives Summary

| Flag/Objective | Value/Proof    |
| :------------- | :------------- |
| Flag           | `flag{1f4a2b6ffeaf4707c43885d704eaee4b}` |

## 6. Lessons Learned & Mitigations

- **For Developers:**
  - **Disable HTML Rendering:** If the application only needs to support Markdown, explicitly disable or strip HTML tags from user input before passing to the PDF renderer.
  - **Input Validation & Sanitization:** Use a robust HTML sanitizer (e.g., DOMPurify, Bleach) to remove potentially dangerous tags like `<iframe>`, `<script>`, `<object>`, `<embed>`.
  - **Restrict Resource Access:** Configure the PDF renderer to use a restricted network namespace or disable external resource fetching entirely. For `wkhtmltopdf`, use flags like `--disable-local-file-access` and disable JavaScript.
  - **Network Isolation:** Implement proper network segmentation. Don't expose internal-only services to servers that process user input.
  - **Content Security Policy (CSP):** While this wouldn't prevent SSRF in PDF generation, CSP can mitigate client-side SSRF attacks.

- **For Security Testers:**
  - Always check for unexpected file format handlers (PDF, Word, Excel, etc.) as they often have different security implications than web browsers.
  - Test for SSRF via multiple payload vectors: iframes, images, styles, scripts, object embeds, etc.
  - Consider that "localhost-only" protection can be bypassed by server-side request generation.
  - Combine techniques: directory enumeration + injection + SSRF can chain into privilege escalation.

