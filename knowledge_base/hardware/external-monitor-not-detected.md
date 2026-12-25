---
id: KB-HRD-003
title: External monitor is not detected
category: hardware
severity: low
tags: [monitor, display, hdmi, usb-c, dock, no signal]
---

# External monitor is not detected

## Symptoms

- The monitor shows "No signal" or stays black.
- The laptop does not list a second display.
- The picture flickers or has the wrong resolution.
- The monitor stopped working after the laptop was docked again.

## Steps

1. Check that the monitor is switched on and that its input matches the cable, for example HDMI or DisplayPort.
2. Unplug the cable at both ends and connect it again firmly.
3. Press Windows+P and choose "Extend" or "Duplicate".
4. If you use a dock, unplug its power for 30 seconds, then reconnect the dock and the laptop.
5. Connect the monitor directly to the laptop without the dock. Try another cable or port as well.
6. Press Windows+Ctrl+Shift+B to restart the graphics driver. The screen goes black for a moment.
7. Open Settings, then System, then Display, select "Detect", and set the recommended resolution.
8. Install pending Windows updates, including optional display drivers, and restart.

## Escalation rule

- Escalate to the Hardware team as **low** priority if the monitor fails with a second cable and a direct connection.
- Escalate as **high** if the laptop's own screen is also black and you cannot work.
- Include the monitor model, dock model, cable type and what you have already tried.
