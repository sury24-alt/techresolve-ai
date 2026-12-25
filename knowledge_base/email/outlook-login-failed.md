---
id: KB-EML-001
title: Cannot sign in to Outlook
category: email
severity: high
tags: [outlook, login, password prompt, need password]
---

# Cannot sign in to Outlook

## Symptoms

- Outlook keeps asking for the password, even when it is correct.
- The status bar shows "Need Password" or "Disconnected".
- Outlook on the desktop fails, but email works in the browser.

## Steps

1. Sign in to Outlook on the web. If this fails too, the problem is your account, so follow the account locked or password reset guide.
2. If the web version works, close Outlook on the desktop completely and reopen it.
3. If you changed your password recently, open Credential Manager on Windows, select Windows Credentials, and remove the saved Outlook and Office entries. Outlook will ask for the new password.
4. In Outlook, open the Send / Receive tab and check that "Work Offline" is off.
5. Approve the MFA prompt on your phone if one appears. A missed prompt looks like a wrong password.
6. Install pending Office updates from File, then Office Account, then Update Options.
7. If it still fails, create a new Outlook profile from Control Panel, then Mail, then Show Profiles.

## Escalation rule

- Escalate to the Email team as **high** priority if web sign-in works but desktop Outlook fails with a new profile.
- Escalate to the Identity team as **high** if web sign-in fails even though the password is correct.
- Never include your password in the ticket. Include the exact error text and the time.
