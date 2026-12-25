---
id: KB-EML-004
title: MFA prompt or code is not working
category: email
severity: high
tags: [mfa, 2fa, authenticator, verification code, new phone]
---

# MFA prompt or code is not working

## Symptoms

- No approval prompt arrives on the phone.
- The six-digit code is rejected.
- You have a new phone and the authenticator app has no company account.
- The phone was lost, reset or replaced.

## Steps

1. Check that the phone has an internet connection and is not in Do Not Disturb mode.
2. Open the authenticator app directly. A waiting prompt often appears only there.
3. Set the phone's date and time to automatic. Codes are rejected if the clock is wrong.
4. On the sign-in page, choose "Sign in another way" and use a different registered method.
5. If you still have the old phone, sign in to the company security page, add the new phone, and only then remove the old one.
6. If a prompt appears that you did not start, select "No, it's not me" and follow the suspicious login guide.

## Escalation rule

- Escalate to the Identity team as **high** priority if you have no working MFA method. An engineer must confirm your identity by video call or in person before resetting MFA.
- Escalate to the Security team as **critical** if you approved a prompt that you did not start.
- MFA must never be reset or turned off by the AI assistant or because of an email request alone.
