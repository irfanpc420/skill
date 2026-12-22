# Bootloader unlock, stock restore and relock

**Plan for a factory reset on both unlock and relock.** Copy photos, documents, app exports and recovery codes to another device. Open samples from the backup and confirm you can sign back in. Some keys and app data cannot be exported. Stop if the only copy of essential data is on the phone. Unlocking changes the device security model and can affect payment, DRM, work apps and warranty coverage.

## Choose the right route

| Device | Decision before making changes |
| --- | --- |
| OnePlus 11 | Check CPH2447, CPH2449, CPH2451 or PHB110 against the original hardware and installed firmware. Verify the exact variant's policy with [OnePlus](https://www.oneplus.com/support). A converted PHB110 running OxygenOS needs a separate stock restoration assessment. Never use a OnePlus 11R package. |
| Google Pixel | Check carrier eligibility and the warnings on the [factory image page](https://developers.google.com/android/images). Follow build-specific instructions, including rollback and slot requirements. |
| Xiaomi, Redmi, POCO | Check current regional rules with [Xiaomi](https://www.mi.com/global/unlock/). Where required, bind the account and device in Mi Unlock status, observe the stated wait and use the approved Mi Unlock utility on its supported OS. |
| Samsung Galaxy | Check the exact model's unlock eligibility and Knox consequences. Use the Download Mode and firmware package procedure in [Magisk's Samsung guide](https://topjohnwu.github.io/Magisk/install.html#samsung-devices). Knox Warranty Bit changes can be permanent. Skip generic Fastboot writes. |
| Other OEMs | Look up eligibility, any required OEM token and the device-specific unlock and restore instructions. Stop if unsupported. |

Host detection works independently of OEM policy. Some manufacturers require a Windows utility even if ADB works on all three platforms.

## Unlock on a supported modern Fastboot device

Use this sequence only when the OEM supports the [standard Android lock interface](https://source.android.com/docs/core/architecture/bootloader/locking_unlocking) for this variant. If already unlocked, skip the reset and go to [image selection](images.md).

1. Complete [host setup](host.md). Record the original build and model. In Developer options enable **OEM unlocking**, authenticate locally and read the warning. If absent or greyed out, check carrier, management and OEM eligibility. An enabled switch only permits a request.
2. With one authorized phone, run `adb reboot bootloader`. Wait for the bootloader screen. Run `fastboot devices` and confirm one target. Check `fastboot getvar product` and `fastboot getvar is-userspace`. Stop for a different product, fastbootd or ambiguous mode.
3. Read the current lock state on screen. Where supported, `fastboot flashing get_unlock_ability` reports whether unlocking is allowed. A result of 0 blocks this path. An unsupported query gives no permission by itself.
4. Confirm the backup and explicit consent to erase. Run **only** `fastboot flashing unlock`. If rejected, record the exact error and stop. Do not guess an alternate OEM or critical unlock command.
5. On the phone read the confirmation. Use the displayed controls, typically volume to highlight **Unlock the bootloader** and power to accept. Cancel if the prompt is unexpected. Allow the wipe to finish. If the phone remains at the bootloader after success, use Start or `fastboot reboot`.
6. Finish Android setup. Re-enable debugging if needed and authorize the computer again. Verify the unlocked indication and re-read the installed build and slot. Obtain stock images for that build before rooting.

## Restore the original software

1. Inventory every change since the last verified factory state. Include patched images, custom kernel, recovery, ROM, AVB changes, alternate slots and any region conversion. If the history is incomplete, a single image cannot establish stock status.
2. For a single known patch, use the [matching unroot procedure](recovery.md). For broader changes, select the manufacturer's full signed restore for the original hardware and region. Verify its version and rollback restrictions. A factory reset clears user data and can leave modified boot partitions intact.
3. On supported Pixels, choose the correct device and compatible official build in [Android Flash Tool](https://flash.android.com/), review the wipe settings and leave locking off during restoration. Follow Google's build-specific instructions. On OnePlus, use the official restore option documented for the original variant. A local OTA may leave modified partitions untouched. If full restoration cannot be established, request an authorized stock reflash from OnePlus.
4. Boot Android normally, complete necessary setup and test another restart. Compare the installed build against the chosen package. Verify that all modified verified-boot components and any slots required by the OEM were restored. Check for pending updates or snapshot merges. A successful boot while unlocked alone cannot prove these checks.

## Relock only after stock verification

Keep the bootloader unlocked if any prerequisite is uncertain. An incompatible image can prevent boot and block Fastboot repair. Relocking is optional after unrooting.

1. Confirm OEM relock support, original region, complete stock restoration, successful boot tests, compatible rollback level, a fresh verified backup and **separate consent for another wipe**.
2. Run `adb reboot bootloader`. Verify `fastboot devices`, product, bootloader mode and current unlocked state again. Do not continue from fastbootd.
3. Only on the verified standard route run `fastboot flashing lock`. Read the phone's confirmation, select the lock action using its displayed controls and allow the reset to complete. Stop on refusal or an unexpected prompt.
4. Start Android if needed. Verify the bootloader reports locked and that stock Android boots. Where available check `adb shell getprop ro.boot.flash.locked` for `1` and `adb shell getprop ro.boot.verifiedbootstate` for the expected OEM state, normally `green`. Investigate discrepancies with the OEM. Disable USB debugging and revoke debugging authorizations when finished.
