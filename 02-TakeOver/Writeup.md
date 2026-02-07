# Challenge Writeup

## CHALLENGE DETAILS:

- **Name:** TakeOver
- **Category:** Web / DNS
- **Platform:** TryHackMe
- **Target:** futurevera.thm (10.48.167.192)
- **Difficulty:** Easy/Medium

## PROVIDED RESOURCES:

- info.txt

## WHAT I DID / STEPS TAKEN:

[Paste your terminal commands, findings, exploits used, or describe what happened]

## FLAGS/GOALS ACHIEVED:

[List flags found or objectives completed]

---

## 1. Challenge Overview

- **Brief description and objectives:**
  The goal is to identify a subdomain takeover vulnerability on `futurevera.thm`. The challenge provides a domain and an IP address.

- **What category of attack/technique is involved:**
  DNS Subdomain Takeover, Virtual Host Enumeration.

## 2. Reconnaissance & Enumeration

- **Tools used:** (e.g., gobuster, ffuf)
- **Key findings:**
  - **Correction:** Removed `https://` from `/etc/hosts` to fix connection errors.
    - **Subdomain Found:** `portal.futurevera.thm` (Status: 200, Size: 69).
  - **Subdomain Found:** `payroll.futurevera.thm` (Status: 200, Size: 70).
  - **Subdomain Found:** `support.futurevera.thm` (Target).
  - **Content:** `portal` and `payroll` return `<h1> ... is only availiable via internal VPN </h1>`. `support` points to an external service.

- **Command:**

  ```bash
  # Correct /etc/hosts entry
  echo "10.48.167.192 futurevera.thm" | sudo tee -a /etc/hosts

  # Gobuster Command
  gobuster vhost -u http://futurevera.thm -w /usr/share/wordlists/SecLists/Discovery/DNS/subdomains-top1million-5000.txt --append-domain

  # Manual Verification of support subdomain
  curl -H "Host: support.futurevera.thm" http://futurevera.thm
  ```

## 3. Background Theory

- **Subdomain Takeover:** occurs when a DNS record (like a CNAME) points to a service (like GitHub Pages, Heroku, AWS S3) that has been deprovisioned or deleted by the owner, but the DNS record was never removed. An attacker can register the resource on the service provider and "take over" the subdomain.

## 4. Vulnerability Analysis

- **What is the vulnerability?**
  The `support.futurevera.thm` subdomain has a CNAME record pointing to an AWS S3 bucket that is identifying itself as the challenge endpoint. Accessing this subdomain reveals the flag.

## 5. Exploitation

- **Step-by-step attack walkthrough:**
  1.  Enumerate subdomains using `gobuster`.
  2.  Identify `support.futurevera.thm` as a valid subdomain.
  3.  Access `support.futurevera.thm` (via browser or curl) to retrieve the flag.

## 6. Privilege Escalation

(Not applicable for this challenge type)

## 7. Tools & Scripts Used

- **gobuster:** For subdomain discovery.
- **curl/Browser:** To verify the takeover and retrieve the flag.

## 8. Visual Diagram

[ASCII art or description]

## 9. Key Techniques Breakdown

| Technique         | Purpose                               | Command/Tool     |
| :---------------- | :------------------------------------ | :--------------- |
| VHost Enumeration | Find hidden subdomains on the same IP | `gobuster vhost` |

## 10. Lessons Learned & Mitigations

- Always clean up DNS records when decommissioning services.
- Regulary audit DNS records for dangling CNAMEs.

## 11. Flags/Objectives Summary

| Flag/Objective | Value/Proof                              |
| :------------- | :--------------------------------------- |
| Flag           | `flag{beea0d6edfcee06a59b83fb50ae81b2f}` |

## 12. References

- [OWASP Subdomain Takeover](https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/02-Configuration_and_Deployment_Management_Testing/10-Test_for_Subdomain_Takeover)
- [External Writeup](https://infosecwriteups.com/takeover-tryhackme-simple-writeup-2023-f88ff3ed2578)
