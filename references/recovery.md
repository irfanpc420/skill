# Maintenance and recovery

Preserve the last working configuration. Record the error, current screen, last successful change, build and slot before attempting repair. If user data is irreplaceable, avoid unlocking, wiping and speculative writes. Encrypted data may become inaccessible after a reset.

## Unroot or migrate managers

1. While Android boots, disable installed modules using the current manager. Reboot and confirm normal startup. Export any settings you need and remove modules through that manager before migrating.
2. **Magisk** — With a matching backup, select **Uninstall Magisk → Complete Uninstall** and allow the restart. Removing only the APK leaves the patch behind.
3. **KernelSU LKM** — Use **Uninstall → Restore stock image** where available with a matching backup. Follow that release's full removal flow for permanent removal. A temporary LKM unload can end at the next boot.
4. **APatch** — Use the supported uninstall option for that release or restore the matching original `boot.img` as below. An old APatch boot patch can remain active even if another manager patches `init_boot`.
5. Follow only the applicable manager step. After a full restart verify root is inactive and the original image was restored. Remove the manager APK when cleanup is complete. A failed `su` request alone cannot establish a stock state.
6. For migration, keep the bootloader unlocked. Recheck the installed build, start from its untouched image and follow [one installation procedure](managers.md). For relocking, complete the separate [stock verification and lock procedure](bootloader.md).

## Roll back a single known image change

Use this only when the bootloader remains unlocked, the last modified partition is known, the build is unchanged, the correct original file is available and the current slot matches the recorded write. Confirm a single device in bootloader Fastboot and obtain consent. If a failed boot caused a slot fallback, stop and identify both builds before any write.

| Last confirmed write | Restore only this original |
| --- | --- |
| Magisk or KernelSU LKM on `init_boot` | `fastboot flash init_boot stock/init_boot.img` |
| APatch or another verified patch on `boot` | `fastboot flash boot stock/boot.img` |

Check the original hash before writing. After a successful write run `fastboot reboot`. If the write fails or Android still loops, preserve the error and investigate other changes. Never lock the bootloader as a repair attempt.

## OTA updates

**Before an update** — Back up data and disable modules. The conservative route is to unroot using the current matching backup, verify normal boot, apply the OEM update, complete its restart and wait for any snapshot merge to finish. Recheck the full build, active slot and kernel. Obtain fresh stock images and re-evaluate manager support.

**After an update** — If Android already rebooted, discard the old patch as a candidate for flashing. Check the manager status and new build before patching. On A/B devices the former active slot can now hold a different build. Do not switch slots to chase root.

**Before the first OTA reboot** — Some managers support installation to the inactive slot on eligible A/B devices. Only use the exact release's documented procedure if the OTA has finished successfully, the system still awaits its first restart and the manager explicitly supports the device. If any detail is unclear, let the official update complete normally and use the fresh-image route.

## Triage by symptom

| Symptom | First action | Stop condition |
| --- | --- | --- |
| ADB unauthorized or Fastboot waiting | Follow [host checks](host.md) in the current mode | Missing, unauthorized or multiple targets |
| Flashing prohibited | Check the bootloader screen and OEM eligibility | A locked phone with unbacked-up data must not be unlocked for recovery |
| Unknown partition or image too large | Compare the selected image, product, slot and mode with the stock manifest | Never trim the file or try a similarly named partition |
| Loop immediately after a patch | Compare the recorded write with the current slot and original hash | Use the single-image rollback only if every condition matches |
| Loop after a module | Use the manager-specific rescue steps below | Do not erase data to disable a module |
| Recovery only or verification warning | Record exact text. Check the OEM's signed recovery options and data impact | A mismatched package or rollback rejection needs review |
| Black screen or Qualcomm 9008 | Check charging, USB enumeration and the OEM's documented force restart | Persistent 9008 needs authorized service. Avoid unknown programmers |

### Module rescue

For Magisk, try the device's documented Android safe mode to disable modules. If authorized ADB becomes available during boot and the installed version supports it, explain that `adb shell magisk --remove-modules` removes **all** Magisk modules and may reboot. Obtain consent before using it. See the [Magisk FAQ](https://topjohnwu.github.io/Magisk/faq.html).

For KernelSU or APatch, use the installed release's own rescue or safe mode instructions. Check [KernelSU's rescue guide](https://kernelsu.org/guide/rescue-from-bootloop.html) or [APatch documentation](https://apatch.dev/). Once Android starts, disable the most recent module, restart and test before re-enabling others individually. If no rescue path is available, assess the matching stock rollback above.
