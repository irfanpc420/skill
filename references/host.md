# Connect from Windows, Linux or macOS

Download [Google SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools) for your host. Extract the archive, then open a terminal **inside** the extracted `platform-tools` folder. The following commands add that folder to this terminal session only. All other guides assume this session or a verified installation on PATH.

### Windows PowerShell

```powershell
$env:Path = (Get-Location).Path + ';' + $env:Path
Get-Command adb.exe, fastboot.exe | Select-Object Name, Source
adb version
fastboot --version
```

Both executables should resolve to the extracted folder. Without the PATH change use `.\adb.exe` and `.\fastboot.exe`. If Windows detects Android but loses the phone after rebooting to Fastboot, inspect Device Manager in that mode. Obtain the correct signed [OEM USB driver](https://developer.android.com/studio/run/oem-usb) for the interface. Do not disable driver signing. If your agent runs under WSL, use native Windows PowerShell for USB unless USB forwarding is already configured.

### Linux · Bash or Zsh

```sh
export PATH="$PWD:$PATH"
command -v adb
command -v fastboot
adb version
fastboot --version
```

If the executable exists but access to the USB device is denied, check `id` and `lsusb`. On Ubuntu, [Android's hardware setup guide](https://developer.android.com/studio/run/device) recommends the following for missing udev rules or group membership. Run only the steps that apply.

```sh
sudo apt install android-sdk-platform-tools-common
sudo usermod -aG plugdev "$USER"
```

Sign out and back in after group changes. Reconnect the phone. On other distributions use the packaged Android udev rules and group policy for that distribution. Avoid running ADB as root or making USB devices world-writable.

### macOS · Zsh or Bash

```sh
export PATH="$PWD:$PATH"
type -a adb fastboot
adb version
fastboot --version
```

Alternatively use `brew install --cask android-platform-tools` if Homebrew is already installed. Select one installation. Android normally needs no OEM driver on macOS. If the phone is missing, unlock the Mac, approve the USB accessory if prompted and check System Information → USB. Test a direct data cable without a dock.

## Confirm the connection

On the phone open Settings → About device → Version on OxygenOS, or Settings → About phone on many other devices. Tap Build number seven times, authenticate locally, then open Developer options under Additional settings or System. Enable USB debugging. OEM unlocking is unnecessary for diagnostics.

On the computer run `adb devices -l`. Approve the RSA prompt only for your computer. Expect exactly one line with state `device`. Redact the first field before sharing anything. For `offline` reconnect, then retry `adb kill-server` and `adb start-server` if no other ADB sessions are needed. For `unauthorized` unlock the screen and check the prompt. If the list is empty, check cable, USB port and host permissions before changing phone settings.

With one authorized Android device, select the checks needed below.

```sh
adb shell getprop ro.product.model
adb shell getprop ro.build.display.id
adb shell getprop ro.build.fingerprint
adb shell getprop ro.boot.slot_suffix
adb shell getprop ro.boot.flash.locked
adb shell getprop ro.boot.verifiedbootstate
adb shell getprop ro.product.cpu.abi
adb shell uname -r
```

A slot suffix such as `_a` corresponds to slot `a`. A reported lock property of `1` normally means locked and `0` means unlocked. Cross-check the bootloader screen. A missing value is unknown. Recovery or sideload may expose limited ADB without a normal shell.

If the phone already displays Fastboot, use these checks instead.

```sh
fastboot devices
fastboot getvar product
fastboot getvar is-userspace
fastboot getvar current-slot
fastboot getvar unlocked
```

Confirm one device before any `getvar`. Some versions print successful results on stderr. `is-userspace: yes` means fastbootd. For bootloader operations choose Reboot to bootloader in the menu or use `fastboot reboot bootloader` on supported devices, then reconnect and check again. `no` indicates bootloader Fastboot. For unknown variables verify on the device screen. Cancel `waiting for any device` with Ctrl+C while still waiting for detection. Never interrupt a write in progress.

## Optional local report

From the skill directory with Platform-Tools on PATH, run `py -3 scripts/preflight.py` on Windows or `python3 scripts/preflight.py` on Linux or macOS. Add `--mode fastboot` for a phone already in Fastboot. The script queries one transport at a time, suppresses device serials and never reboots or flashes. ADB may start its local server and request USB authorization. Review the report before sharing. A successful report only confirms collection.
