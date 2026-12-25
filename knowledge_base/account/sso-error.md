---
id: KB-ACC-004
title: Single sign-on (SSO) error when opening an application
category: account
severity: medium
tags: [sso, saml, single sign-on, AADSTS50105, AADSTS50011, redirect loop]
---

# Single sign-on (SSO) error when opening an application

## Symptoms

- The application returns to the sign-in page again and again.
- The page shows `AADSTS50105` (you are not assigned to the application).
- The page shows `AADSTS50011` (the redirect address is not configured correctly).
- Other company applications open normally.

## Steps

1. Open the application from the company app portal instead of an old bookmark.
2. Open a private browser window and sign in with your company account. If this works, clear the browser's cookies for the application.
3. Sign out of any personal account in the same browser.
4. Check that the date and time on the laptop are correct.
5. For `AADSTS50105`, follow the access request guide, because you need to be added to the application.
6. For `AADSTS50011`, do not keep retrying. The application settings have to be fixed by an engineer.
7. Ask a colleague whether the same application opens for them.

## Escalation rule

- Escalate to the Identity team as **medium** priority for `AADSTS50011`, or if a private window also fails.
- Escalate as **high** if everyone is locked out of a business application.
- Include the application name, error code, correlation ID and time from the error page.
