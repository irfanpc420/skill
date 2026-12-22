# Install and verify one root manager

These are initial installations on an eligible, [unlocked](bootloader.md) Fastboot device. Complete the [stock image checks](images.md) first. Use only one manager at a time. If changing methods, [return to a clean baseline](recovery.md) before patching. Root can change app compatibility and makes any app granted superuser access highly privileged.

| Choose | When it fits | Check before continuing |
| --- | --- | --- |
| [Magisk](#magisk) | Standard ramdisk patching and Magisk modules | Supported image location |
| [KernelSU LKM](#kernelsu-lkm) | A supported kernel with loadable module support | Manager compatibility and kernel interface |
| [APatch](#apatch) | A supported ARM64 kernel and a kernel-image patch | Kernel configuration and original boot image |

Install the stable manager APK from its official release page on the target phone. If Android requests permission to install from that source, grant it only for this installation and revoke it afterward. A manager can be installed before root is active.

## Magisk

[Releases](https://github.com/topjohnwu/Magisk/releases) · [Installation](https://topjohnwu.github.io/Magisk/install.html)

1. Open Magisk and check **Ramdisk** on the home screen. If the result conflicts with the device's known layout or requires recovery mode, pause and use the device-specific upstream procedure.
2. In the **Magisk** card tap **Install**. Choose **Patch firmware / image → Select from storage** or **Select and Patch a File**, depending on the release. Select the exact stock image copied to Downloads. On a confirmed OnePlus 11 separate-ramdisk build this is `init_boot.img`.
3. Start patching on that same phone. Wait for completion and record the generated path. Leave the stock file intact. Follow [Transfer and flash](#transfer-and-flash) using the corresponding target.
4. After boot, open Magisk, allow any required additional setup and reboot when prompted. Confirm **Installed** shows a version. Manage granted apps under **Superuser**.

## KernelSU LKM

[Releases](https://github.com/tiann/KernelSU/releases) · [Installation](https://kernelsu.org/guide/installation.html)

1. Open KernelSU Manager. **Not installed** on a supported kernel is the normal starting state. Stop at **Unsupported**. If already working, identify the existing installation before changing it.
2. Check `adb shell uname -r` against the release's kernel module interface (KMI) requirements. The Android release shown in Settings can differ from the kernel's Android branch. Do not substitute a prebuilt kernel from a different device. Current upstream releases use LKM for this route.
3. Tap the install icon at the top right and choose **Select a file**. Use the original generic ramdisk image from the selection table. Choose **Backup as stock image** when available. Retain your independent copy. Stop if the manager cannot select a compatible module.
4. Record the patched output and use [Transfer and flash](#transfer-and-flash). After boot open Manager to finish setup. Confirm KernelSU reports **Working** and the expected mode or version. Use **Superuser** to authorize only the intended app. Direct installation and inactive-slot installation are separate maintenance features.

## APatch

[Releases](https://github.com/bmax121/APatch/releases) · [Installation](https://apatch.dev/install) · [Upgrade notes](https://apatch.dev/update)

1. Confirm `arm64-v8a`, a kernel release supported by this APatch version and `CONFIG_KALLSYMS=y`. Prefer `CONFIG_KALLSYMS_ALL=y`. Check the exact kernel build configuration or the upstream support notes. If access to `/proc/config.gz` is unavailable, its absence proves nothing. Do not assume compatibility.
2. Select the patch icon → **Select a boot image to patch**. Use **stock `boot.img`** even on a OnePlus 11 with `init_boot`. Never reuse a Magisk or KernelSU output.
3. Follow the installed release's authentication flow. Some versions verify the manager signature. If prompted for a SuperKey, generate a unique strong value locally that meets the displayed requirements, save it privately and never paste it into chat or logs.
4. Tap **Start**. Record the generated image path and use the **boot** route below. After boot open the same official Manager, authenticate locally if requested and finish AndroidPatch installation if offered. Verify the manager reports an active installation and the intended app is authorized.

## Transfer and flash

1. Use `adb shell ls -lt /sdcard/Download` locally to identify the exact output from the patch log. Do not share the directory listing. Replace `OUTPUT.img` with that basename. For an `init_boot` patch run `adb pull /sdcard/Download/OUTPUT.img patched-init_boot.img`. For a `boot` patch run `adb pull /sdcard/Download/OUTPUT.img patched-boot.img`. Never use a wildcard or rename a file to change its intended partition.
2. Verify the transfer, record its hash and ensure the patched output differs from the stock input. Recheck the installed build and slot. Confirm the original image is accessible offline and the user approves the specific write.
3. Run `adb reboot bootloader`. Check `fastboot devices`, product, lock state, mode and current slot using [host setup](host.md). The active slot must match the recorded Android slot on A/B devices. Stop on disagreement or a pending update.
4. Choose **one** command from the table. These examples use the active slot on devices supporting standard partition resolution. Never append an unverified slot suffix.

| Confirmed patched input | Single write |
| --- | --- |
| Magisk or KernelSU LKM using `init_boot.img` | `fastboot flash init_boot patched-init_boot.img` |
| Magisk or KernelSU LKM using `boot.img`, or APatch | `fastboot flash boot patched-boot.img` |

5. Verify sending **and** writing completed with `OKAY` and no failure. Only after success run `fastboot reboot`. If a write fails, preserve the error and use [recovery](recovery.md). Do not try the other row.

## Verify actual root access

Boot fully, check the selected manager and test one trusted local app before installing modules. Optionally run `adb shell su -c id` from a trusted authorized computer. Some managers require enabling the Shell entry first. Only grant access if the user intends to trust that computer. A result containing `uid=0` confirms that session received root. A denial can reflect policy. Check the manager before attempting another patch. Revoke temporary Shell access and restart once to verify persistence.
