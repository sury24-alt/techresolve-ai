---
id: KB-NET-005
title: Browser shows a proxy error
category: network
severity: medium
tags: [proxy, ERR_PROXY_CONNECTION_FAILED, 407, blocked site]
---

# Browser shows a proxy error

## Symptoms

- The browser shows `ERR_PROXY_CONNECTION_FAILED` or "Unable to connect to the proxy server".
- A page shows "407 Proxy Authentication Required".
- Browsing works in the office but fails at home, or the other way round.
- A page says that the site is blocked by company policy.

## Steps

1. Check which network you are on. The company proxy is reachable only from the office or through the VPN.
2. At home, connect to the VPN and reload the page.
3. On Windows, open Settings, then Network and Internet, then Proxy. Keep "Automatically detect settings" on and turn off any manual proxy that IT did not set.
4. For error 407, lock the laptop and sign in again so that your current password is used.
5. Close every browser window, reopen the browser and try again.
6. If a site is blocked by policy, do not try to get around the block. Raise an access request with the business reason.

## Escalation rule

- Escalate to the Network team as **medium** priority if the proxy error continues on the office network after signing in again.
- Send requests to unblock a site to the Security team as **low** priority with the site address and business reason.
- Escalate to the Security team as **high** if a manual proxy that you did not set keeps returning, because malware can cause this.
