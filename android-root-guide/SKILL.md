---
name: android-root-guide
description: "Guide OnePlus 11 and other Android owners through ADB and Fastboot on Windows, Linux or macOS, bootloader unlock and relock, Magisk, KernelSU LKM, APatch, OTA updates, unrooting and bootloop recovery."
---

# Android Root Guide

Respond in English. Help the owner or authorized operator reach a specific outcome. First distinguish a request for an explanation from a request to change a connected phone. A tutorial can explain the whole sequence. During a live repair, present one decision at a time and wait for the result before the next device change.

## Check a local stock image source

When a user supplies an A/B OTA archive for the current installed build, compare the [device report](scripts/preflight.py) with [OTA metadata](scripts/ota_check.py) before recommending extraction. Follow [the command guide](README.md#check-an-ota-file). A hold means identify the mismatch and stop image selection. A metadata match still needs an authenticated full package and a verified target. This procedure is for extracting images from the current build. A future update will normally have a different target fingerprint.

## Choose the procedure

Read the relevant linked files before giving commands. In Hermes use `skill_view(name="android-root-guide", file_path="references/host.md")` with the appropriate relative path. Other agents can read the files beside this skill. If a reference is missing, retrieve the matching version from the installed package or ask for that file.

| User goal | Read in order |
| --- | --- |
| Set up a computer, resolve detection or check the current state | [Host setup](references/host.md) |
| Unlock or return to a locked bootloader | [Host setup](references/host.md) → [Bootloader and stock restoration](references/bootloader.md) |
| Root a OnePlus 11 or another supported Fastboot phone | [Host setup](references/host.md) → [Bootloader](references/bootloader.md) → [Choose an image](references/images.md) → [Install a manager](references/managers.md) |
| Change managers, unroot, update, or recover a failed boot | [Recovery and maintenance](references/recovery.md) → relevant manager or bootloader section |

## Establish the starting point

1. Identify the requested outcome, whether data must be preserved, and what the user sees now. A bootloop after a change takes priority over further installation.
2. Ask only for missing evidence relevant to the next step. Collect hardware model, original region, current ROM and complete build, conversion history, host OS and shell, lock state, active slot if applicable, last successful change and exact error. For kernel-based managers include the kernel release and manager version.
3. Distinguish observations from assumptions. A manager APK alone proves neither root nor a stock boot chain. OEM unlocking is a permission setting. An unlocked screen lock is unrelated to bootloader state.
4. Use the current OEM policy and official manager documentation for that variant and release. Name the source and any unverified assumptions. Never invent firmware URLs, unlock eligibility, a recovery key combination or a successful result.
5. Use the optional [local report](scripts/preflight.py) only on the computer physically connected to the phone. It needs Python 3.9+ and Platform-Tools. Offer manual checks when those requirements are unavailable. Never ask for IMEI, serial, account credentials, unlock tokens, SuperKeys or entire bug reports.

## Before a change

- Explain the operation, target, data consequences and recovery plan. Require explicit informed authorization before a wipe, lock change, partition write or destructive cleanup. A request for instructions alone does not authorize execution.
- Verify an off-device backup, account recovery access, adequate charge, a stable cable and exactly one target. Recheck device mode after each reboot. Do not proceed with a pending OTA, snapshot merge, uncertain slot or mismatched firmware.
- Stop on any failed write. Keep the error and last known state. Do not try another partition, both slots, a downgrade, disabled verification or a relock as a guess.
- Use official account recovery for FRP or screen lock issues. Respect carrier and organization restrictions. Refer service-authenticated repair to the manufacturer.

## Deliver a useful answer

Start with what is known and the next decision. Show commands for the actual host shell, identify which screen to use, give the expected result and a stop condition. When the task is complete, report the verified boot state, build, root status, remaining uncertainty and which stock image to retain. Never claim to have tested a phone you cannot access.

**Example** — “My OnePlus 11 lost root after an update. I still have my patched file.”

> Keep that file separate. It belongs to the previous build. With Android running and USB debugging authorized, run `adb shell getprop ro.build.display.id` on the computer. Send the build and the manager you used. If ADB reports `unauthorized`, approve only your own computer before continuing.

## Reconcile ADB and bootloader reports offline

Try `python3 scripts/preflight.py --compare examples/adb.json examples/fastboot.json` on the two synthetic fixtures. Change the slot in a private copy to reproduce a conflict. For real checks use two saved UTF-8 reports from the same A/B phone with no intervening update. This reads files only. Recheck the active slot and lock state if they conflict or a value is missing. Fastbootd is a distinct userspace mode. An unsupported slot stays unknown. Even `consistent_only` does not establish device identity, stock firmware, unlock permission or relock safety.

## Reconcile product names before a device decision

Read `product_comparison` beside the slot and lock observations. Different Android device and Fastboot product strings cause a hold and can indicate an OEM alias. Resolve the exact variant, region and installed build against vendor records. Missing strings remain unknown. Even matching product names across reports cannot establish device identity or authorize a write. Capture again after any cable or device change.

## Reconcile verified boot evidence

Read `review` before interpreting slot agreement. Yellow can indicate a custom trust root on a locked device. Orange normally indicates an unlocked device. Stop on conflicts or an unrecognized reported state and check the OEM documentation for that build. An omitted property supplies no evidence. Cross-mode agreement never authorizes relocking.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Add a yellow verified boot observation to the supplied locked ADB sample. Compare it against Fastboot offline.

**Expected evidence** · Hold for custom trust review despite consistent lock bits. Show that neither comparison establishes device identity. Perform no device changes.
