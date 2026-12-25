---
id: KB-SFT-001
title: Software installation fails
category: software
severity: medium
tags: [install, installer, error 1603, error 1618, 0x80070005, admin rights]
---

# Software installation fails

## Symptoms

- The installer stops with error 1603 (fatal error) or 1618 (another installation is running).
- Error `0x80070005` or "Access is denied" appears.
- Windows asks for an administrator username and password.
- The Company Software Center shows "Failed".

## Steps

1. Look for the application in the Company Software Center. Approved software installs from there without administrator rights.
2. If it is not listed, do not download it from another website. Raise a software request in the IT portal.
3. Check that you have at least 10 GB of free disk space and are connected to the office network or VPN.
4. For error 1618, wait for the other installation or Windows update to finish, restart, and try again.
5. For error 1603, uninstall any older version, restart, and select "Retry" in the Software Center.
6. For error `0x80070005`, do not try to get around the block. An engineer has to install the software.

## Escalation rule

- Escalate to the Software team as **medium** priority if an approved application fails twice after a restart.
- Send requests for software that is not approved to the Software team as **low** priority with the business reason. The Security team reviews them.
- The AI assistant must not share administrator credentials or suggest turning off the antivirus.
