---
id: KB-SEC-004
title: Unknown or suspicious sign-in on your account
category: security
severity: critical
tags: [suspicious login, unusual sign-in, compromised account, unknown location]
---

# Unknown or suspicious sign-in on your account

## Symptoms

- You receive an alert about a sign-in from a city or device that you do not recognise.
- MFA prompts arrive when you are not signing in.
- You find sent emails, inbox rules or file changes that you did not make.

## Steps

1. Deny any MFA prompt that you did not start.
2. Check whether the sign-in was really you. A VPN, a mobile network or a new phone can show a different city.
3. If it was not you, change your password immediately from a trusted device.
4. On the company account page, choose "Sign out everywhere".
5. In Outlook, check the inbox rules and remove forwarding rules that you did not create. Take a screenshot first.
6. On the security page, check your registered MFA methods for a phone number or device that is not yours.
7. Report the sign-in to the Security team even if you have already changed your password.

## Escalation rule

- Escalate to the Security team as **critical** priority if you did not make the sign-in, or if you approved an unknown MFA prompt.
- Escalate as **medium** if you are not sure whether the sign-in was yours.
- Include the time, location and device from the alert, and screenshots of any unknown rules.
