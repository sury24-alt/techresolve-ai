---
id: KB-EML-002
title: Outlook is not syncing new email
category: email
severity: medium
tags: [outlook, sync, send receive, outbox, cache]
---

# Outlook is not syncing new email

## Symptoms

- New email appears on the phone or in the browser but not in desktop Outlook.
- Sent messages stay in the Outbox.
- The status bar shows "Trying to connect" or "Updating this folder" for a long time.
- Search does not find recent messages.

## Steps

1. Check Outlook on the web. If new mail is missing there too, the problem is not your laptop.
2. In Outlook, open the Send / Receive tab, turn off "Work Offline", and select "Send/Receive All Folders".
3. Look in the Outbox for a message with a large attachment. Delete it or move it to Drafts, because it can block other mail.
4. Check that the mailbox is not full. If it is, follow the mailbox full guide.
5. Start Outlook in safe mode by running `outlook.exe /safe`. If it syncs, disable add-ins one at a time from File, then Options, then Add-ins.
6. Right-click the affected folder, open Properties, and select "Clear Offline Items". Outlook downloads the folder again.
7. Restart the laptop and leave Outlook open for 15 minutes while it catches up.

## Escalation rule

- Escalate to the Email team as **medium** priority if mail is missing in Outlook on the web, or if sync still fails after safe mode.
- Escalate as **high** if several employees stop receiving email at the same time.
- Include the time of the last received message and one example of a missing email.
