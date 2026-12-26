---
id: KB-HRD-004
title: Laptop battery drains fast or does not charge
category: hardware
severity: medium
tags: [battery, charger, not charging, swollen battery, power]
---

# Laptop battery drains fast or does not charge

## Symptoms

- The battery runs out in under two hours of normal work.
- The laptop shows "Plugged in, not charging".
- The laptop turns off as soon as the charger is removed.
- The case is bulging, or the touchpad is raised or hard to click.

## Steps

1. Look at the laptop from the side. If the case is bulging, shut it down, unplug it and stop using it. Do not continue with the other steps.
2. Check the charger, cable and port for damage. Try another wall socket.
3. Use the original charger or a company-approved one. A low-power phone charger cannot charge a laptop.
4. Charging that stops at 80% is usually a battery protection setting and not a fault.
5. Shut down the laptop, disconnect the charger and dock, hold the power button for 15 seconds, then connect the charger and start it.
6. Lower the screen brightness and check Settings, then System, then Power and battery, for apps that use a lot of power.
7. On Windows, run `powercfg /batteryreport` and compare the full charge capacity with the design capacity.

## Escalation rule

- Escalate to the Hardware team as **critical** priority if the battery is swollen, hot, leaking or smells. This is a fire risk, so do not charge, press or post the laptop.
- Escalate as **medium** if a known good charger does not charge the laptop.
- Escalate as **low** for a replacement battery if the full charge capacity is below 60% of the design capacity.
