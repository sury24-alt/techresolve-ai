# Knowledge base

IT support documents for a fictional company. The assistant answers only from these documents and cites their `id`.

Every document has the same structure, which `backend/tests/test_knowledge_base.py` checks:

- **Front matter:** `id` (used in citations), `title`, `category` (same as the folder), `severity` (the usual priority) and `tags`.
- **Symptoms:** how an employee would describe the problem. Search matches against this.
- **Steps:** what the employee can safely do.
- **Escalation rule:** when a human must take over, which team, and at what priority.

The policies in them, such as password length and response rules, are sample values.

| ID | Document | Severity |
| --- | --- | --- |
| KB-NET-001 | [VPN connection fails or keeps dropping](network/vpn-connection-failed.md) | high |
| KB-NET-002 | [Office WiFi keeps disconnecting](network/wifi-disconnecting.md) | medium |
| KB-NET-003 | [Websites do not open because of DNS errors](network/dns-not-resolving.md) | medium |
| KB-NET-004 | [Internet connection is slow](network/slow-internet.md) | low |
| KB-NET-005 | [Browser shows a proxy error](network/proxy-error.md) | medium |
| KB-EML-001 | [Cannot sign in to Outlook](email/outlook-login-failed.md) | high |
| KB-EML-002 | [Outlook is not syncing new email](email/outlook-not-syncing.md) | medium |
| KB-EML-003 | [Mailbox is full](email/mailbox-full.md) | medium |
| KB-EML-004 | [MFA prompt or code is not working](email/mfa-not-working.md) | high |
| KB-SEC-001 | [Report a suspicious or phishing email](security/phishing-email.md) | high |
| KB-SEC-002 | [Antivirus or malware alert on a laptop](security/malware-alert.md) | critical |
| KB-SEC-003 | [Laptop or company phone lost or stolen](security/lost-or-stolen-laptop.md) | critical |
| KB-SEC-004 | [Unknown or suspicious sign-in on your account](security/suspicious-login.md) | critical |
| KB-SEC-005 | [USB drive is blocked or a USB drive was found](security/usb-device-policy.md) | medium |
| KB-ACC-001 | [Account is locked](account/account-locked.md) | high |
| KB-ACC-002 | [Reset a forgotten or expired password](account/password-reset.md) | medium |
| KB-ACC-003 | [Request access to an application or shared folder](account/access-request.md) | low |
| KB-ACC-004 | [Single sign-on (SSO) error when opening an application](account/sso-error.md) | medium |
| KB-HRD-001 | [Laptop is running slowly](hardware/slow-laptop.md) | medium |
| KB-HRD-002 | [Printer is not printing](hardware/printer-not-working.md) | low |
| KB-HRD-003 | [External monitor is not detected](hardware/external-monitor-not-detected.md) | low |
| KB-HRD-004 | [Laptop battery drains fast or does not charge](hardware/battery-not-charging.md) | medium |
| KB-SFT-001 | [Software installation fails](software/installation-failed.md) | medium |
| KB-SFT-002 | [Software license or activation error](software/license-error.md) | medium |
| KB-SFT-003 | [Application crashes or does not open](software/application-crash.md) | medium |
