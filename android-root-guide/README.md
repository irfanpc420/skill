# Android Root Guide

**OnePlus 11 and other Android devices** · Windows, Linux and macOS · English

A skill for Hermes Agent and other assistants that read [SKILL.md](SKILL.md). It guides you from identifying your phone to verifying root or returning to stock. The optional Python tool collects device information. All partition changes are manual decisions.

[Download ZIP](https://github.com/irfanpc420/skill/archive/refs/heads/main.zip) · [Install](#install) · [Connect a phone](references/host.md) · [Recover a failed boot](references/recovery.md)

> [!WARNING]
> Unlocking and relocking can each erase the phone. Locking with incompatible firmware can prevent it from booting. Verify a backup and the original hardware variant before changing the bootloader.

## Check an OTA file

From this folder in Bash with one authorized Android phone, capture a fresh local report. Use a new filename and keep it private. In Windows PowerShell use UTF-8 output, for example `py -3 scripts/preflight.py | Set-Content -Encoding utf8 device.json`.

```sh
python3 scripts/preflight.py > device.json
python3 scripts/ota_check.py device.json firmware.zip
```

[The comparator](scripts/ota_check.py) checks A/B text metadata, the payload marker, exact installed fingerprint, device code, patch date, source-build constraints and downgrade or wipe flags. It does not extract images, flash a device, validate signatures or prove payload completeness. Exit 0 means metadata matched only. Exit 1 means hold. Exit 2 means invalid or unsupported input, including protobuf-only metadata. Keep image selection blocked on either failure. The tool targets the current installed build, not an OTA upgrade decision.

## Start with your goal

| I want to… | Open this guide |
| --- | --- |
| Connect a phone to my computer | [Platform-Tools, drivers, udev, USB authorization and mode checks](references/host.md) |
| Unlock or relock the bootloader | [Eligibility, phone prompts, stock restoration and verification](references/bootloader.md) |
| Find my stock image | [Firmware matching, SHA-256, payload extraction and rollback records](references/images.md) |
| Root for the first time | [Magisk](references/managers.md#magisk) · [KernelSU LKM](references/managers.md#kernelsu-lkm) · [APatch](references/managers.md#apatch) |
| Switch managers, install an OTA or fix a bootloop | [Unroot, restore, update and recover](references/recovery.md) |

**Why the manager matters** — A OnePlus 11 build with a separate generic ramdisk usually uses `init_boot.img` for Magisk or KernelSU LKM. APatch modifies the kernel in `boot.img`. Always check the installed build and kernel before choosing a file.

## Install

Open the [hub archive](https://github.com/irfanpc420/skill/archive/refs/heads/main.zip) and copy the complete `android-root-guide` folder into your agent's skills directory. Keep `references/`, `scripts/` and `tests/` beside `SKILL.md`.

The default Hermes path is `~/.hermes/skills/android-root-guide/SKILL.md`. For a custom profile use its active Hermes home. If you cloned the old single-skill repository directly into that path, preserve local changes and move that clone outside the skills directory before installing this folder.

Start a fresh session and ask the agent to load `android-root-guide` and summarize the setup steps for your computer. Run USB commands on the host that actually sees the phone. If Hermes runs remotely, share only the relevant redacted results.

## Try a request

> I have a OnePlus 11 on OxygenOS and a Linux laptop. Help me confirm whether I can unlock it. Stop before the reset.

> Compare Magisk, KernelSU and APatch for my current kernel. Show me which image I need and how to save a rollback copy.

> My phone loops after installing a module. Fastboot works on my Mac. I need to preserve my photos.

## Optional device report

Install [Platform-Tools](references/host.md) and Python 3.9 or newer. Open the installed skill directory and choose the command for the phone's **current** mode.

| Host | Android with debugging authorized | Bootloader or fastbootd |
| --- | --- | --- |
| Windows | `py -3 scripts/preflight.py` | `py -3 scripts/preflight.py --mode fastboot` |
| Linux or macOS | `python3 scripts/preflight.py` | `python3 scripts/preflight.py --mode fastboot` |

The [script](scripts/preflight.py) uses only the Python standard library. It checks one transport at a time and outputs JSON without the detected serial number. Exit code `0` means the requested fields were collected, `1` means some are unknown and `2` means the probe could not proceed. No result authorizes a flash.

## Scope and testing

The primary workflow targets the OnePlus 11. Other devices need their own firmware and OEM approval. Samsung Download Mode, carrier restrictions and vendor-specific unlock utilities can change the available procedure. This repository contains no firmware, privileged credentials or automatic flasher.

Run `python3 -m unittest discover -s tests -v` or `py -3 -m unittest discover -s tests -v` from the skill directory. The [tests](tests/test_preflight.py) simulate device responses. They do not certify a particular phone, build or OS.

## Reconcile ADB and bootloader reports offline

Try `python3 scripts/preflight.py --compare examples/adb.json examples/fastboot.json` on the two synthetic fixtures. Change the slot in a private copy to reproduce a conflict. For real checks use two saved UTF-8 reports from the same A/B phone with no intervening update. This reads files only. Recheck the active slot and lock state if they conflict or a value is missing. Fastbootd is a distinct userspace mode. An unsupported slot stays unknown. Even `consistent_only` does not establish device identity, stock firmware, unlock permission or relock safety.

[MIT License](LICENSE)
