---
id: KB-EML-003
title: Mailbox is full
category: email
severity: medium
tags: [mailbox full, quota, storage, 5.2.2, archive]
---

# Mailbox is full

## Symptoms

- Outlook shows "Your mailbox is full" or "Your mailbox is almost full".
- You cannot send email.
- People who write to you get a bounce message with code 5.2.2.

## Steps

1. In Outlook, open File and check the storage bar to see how much space is used.
2. Right-click Deleted Items and select "Empty Folder". Do the same for Junk Email.
3. Search with `size:>10MB` to find large messages. Save the attachments that you need to OneDrive, then delete the messages.
4. Check Sent Items for large attachments, because sent mail also counts towards the limit.
5. Move old messages to the online archive if it is available in your folder list.
6. Wait up to one hour for the storage figure to update, then send a test email.
7. Share files as OneDrive links instead of attachments to stop the mailbox filling up again.

## Escalation rule

- Escalate to the Email team as **medium** priority if the mailbox is still full after cleanup, or if you need an online archive.
- Escalate to the Email team as **low** for a larger quota, with approval from your manager.
- Do not delete messages that are under a legal hold. Ask the Legal team first.
