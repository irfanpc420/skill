# Select and preserve the correct image

## Match the firmware before extracting anything

1. Record the original hardware model and region, installed ROM, complete build ID, fingerprint, security patch level (`adb shell getprop ro.build.version.security_patch`), slot and kernel release. Keep identifiers private. Match the phone's Settings screen as well as the software properties.
2. Obtain an official **full** package for the installed build. Use [OnePlus Support](https://www.oneplus.com/support), the manufacturer's update channel or [Google factory images](https://developers.google.com/android/images). For a custom ROM use the exact installed ROM's own release and kernel documentation. Do not substitute a nearby build or another region. If only a newer full build is available, finish a supported update first and then take a fresh inventory.
3. Save the source URL and compare the package hash with the publisher's value when provided. A locally generated checksum records file identity and cannot authenticate an unknown download. Never accept another user's patched image.
4. Work in a new folder for this build. Use `firmware.zip` below as a local example filename. Keep the original archive and extracted stock files unchanged.

| Host | Calculate SHA-256 |
| --- | --- |
| Windows PowerShell | `Get-FileHash -Algorithm SHA256 .\firmware.zip` |
| Linux | `sha256sum firmware.zip` |
| macOS | `shasum -a 256 firmware.zip` |

## Extract the stock files

For a Google factory archive, open the matching inner `image-…zip` and extract the required raw image. For a full OTA containing `payload.bin`, extract that file with an archive utility. One optional third-party extractor is [payload-dumper-go](https://github.com/ssut/payload-dumper-go/releases). Choose a trusted release for the computer's OS and CPU. Put its executable on PATH, check its help and list partitions first.

```sh
payload-dumper-go -l payload.bin
```

If both partitions are listed, this extracts only those two into a new folder.

```sh
payload-dumper-go -p boot,init_boot -o stock payload.bin
```

For a verified boot-only layout use `payload-dumper-go -p boot -o stock payload.bin`. Stop if the extractor needs a base image, reports integrity errors or fails to produce the selected partition. Do not treat an incremental payload as a full image.

## Choose one row

| Method | Required evidence | Stock input | Fastboot target |
| --- | --- | --- | --- |
| Magisk or KernelSU LKM on a typical OnePlus 11 | Separate generic ramdisk in `init_boot` confirmed for this build | `stock/init_boot.img` | `init_boot` |
| Magisk or KernelSU LKM on a supported boot-ramdisk device | Generic ramdisk confirmed in `boot` | `stock/boot.img` | `boot` |
| APatch | Compatible ARM64 kernel in `boot`, even when `init_boot` also exists | `stock/boot.img` | `boot` |

Partition presence is only one clue. Check the device layout and manager's instructions together. For recovery-based Magisk, `vendor_boot`, Samsung AP packages or an unusual kernel layout, leave this table and follow the exact upstream device procedure. Do not infer the target from the current Android version. Never try `fastboot boot` with an `init_boot` image.

## Prepare a rollback record

Hash the stock input using the same host command as above with the image path. Store a second copy off the phone. Create a short record before patching and update it after the write.

```text
Model / original region / ROM / full build
Source URL / archive SHA-256 / stock image SHA-256
Manager version / kernel release / patch method
Active slot before write / intended partition / stock file path
Patched file path / SHA-256 / write result / boot result
```

Copy **only the chosen input** to the phone. For example, with the confirmed OnePlus 11 ramdisk route, run `adb push stock/init_boot.img /sdcard/Download/init_boot.img`. For APatch or a verified boot route use `adb push stock/boot.img /sdcard/Download/boot.img`. Check for a successful transfer and continue with [the selected manager](managers.md).
