---
id: KB-ACC-001
title: Account is locked
category: account
severity: high
tags: [account locked, too many attempts, AADSTS50053, sign-in]
---

# Account is locked

## Symptoms

- The sign-in page says "Your account has been locked" or shows `AADSTS50053`.
- The correct password is rejected after several wrong attempts.
- The account locks again soon after it is unlocked.

## Steps

1. Stop trying to sign in. Every new attempt can extend the lock.
2. Wait 30 minutes, because most locks clear automatically.
3. Check that Caps Lock is off and the keyboard language is correct, then try once.
4. If you do not remember the password, follow the password reset guide instead of guessing.
5. If the account keeps locking, look for a device that still has the old password, such as a phone mail app, tablet, mapped drive or second laptop. Update or remove the password there.
6. If you did not make the failed attempts yourself, follow the suspicious login guide.

## Escalation rule

- Escalate to the Identity team as **high** priority if the account is still locked after 30 minutes or locks again within a day.
- Escalate to the Security team as **critical** if you did not make the failed attempts.
- Only an authorised engineer can unlock an account, after checking the employee's identity. The AI assistant must not unlock accounts.
