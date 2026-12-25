---
id: KB-NET-003
title: Websites do not open because of DNS errors
category: network
severity: medium
tags: [dns, ERR_NAME_NOT_RESOLVED, DNS_PROBE_FINISHED_NXDOMAIN, server not found]
---

# Websites do not open because of DNS errors

## Symptoms

- The browser shows `ERR_NAME_NOT_RESOLVED` or `DNS_PROBE_FINISHED_NXDOMAIN`.
- Some websites or internal tools open and others do not.
- Teams or other apps work, but websites do not load by name.

## Steps

1. Check the address for typing mistakes, and try a second website.
2. If only internal sites fail, connect to the VPN and try again. Internal names resolve only on the company network.
3. Clear the DNS cache. On Windows, run `ipconfig /flushdns` in Command Prompt. On macOS, run `sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder` in Terminal.
4. Run `nslookup` followed by the site name. If it returns an address, the problem is in the browser, so clear the browser cache or try a private window.
5. Check that DNS is set to automatic in the network adapter settings. Manually entered DNS servers often break internal names.
6. Restart the laptop and, at home, the router.

## Escalation rule

- Escalate to the Network team as **medium** priority if `nslookup` fails for a company site while you are on the office network or VPN.
- Escalate as **critical** if many employees cannot resolve internal names, because the company DNS server may be down.
- Include the full site name, the `nslookup` output and the network used.
