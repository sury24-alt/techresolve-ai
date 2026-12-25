---
id: KB-NET-001
title: VPN connection fails or keeps dropping
category: network
severity: high
tags: [vpn, remote access, error 809, error 691]
---

# VPN connection fails or keeps dropping

## Symptoms

- The VPN client stays on "Connecting" and then times out.
- Windows shows error 809 (cannot reach the VPN server) or error 691 (sign-in rejected).
- The VPN connects, but internal sites and shared drives do not open.
- The connection drops every few minutes.

## Steps

1. Open a public website to confirm that the internet works without the VPN. If it does not, follow the slow internet or WiFi guide first.
2. Check that the date, time and time zone on the laptop are correct. A wrong clock makes certificate checks fail.
3. Quit the VPN client completely, reopen it, and select the company profile again.
4. For error 691, sign in to the company portal in a browser with the same username and password. If that also fails, follow the account locked or password reset guide.
5. For error 809, try a different network such as a mobile hotspot. If the hotspot works, the first network is blocking VPN traffic (UDP ports 500 and 4500).
6. If the VPN connects but internal sites do not open, disconnect, run `ipconfig /flushdns` in Command Prompt, and reconnect.
7. Install pending VPN client updates from the Company Software Center and restart the laptop.

## Escalation rule

- Escalate to the Network team as **high** priority if the VPN still fails on two different networks after all steps.
- Escalate as **critical** if several employees report the same failure at the same time, because the VPN gateway may be down.
- Include the error code, the time of the last attempt, the network used and the VPN client version.
