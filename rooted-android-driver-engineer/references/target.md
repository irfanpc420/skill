# Device identity and recovery

## Minimize the data collected

Use the manager's About page for its exact name, app version, kernel component version and operating mode. For a device-specific request record the original hardware region, ROM, full build, kernel release and changes since the last successful boot. Keep serials, identifiers and private logs out of the report.

From the computer physically attached to one authorized device, check `adb devices` locally. With multiple devices stop and select the intended one. In Windows PowerShell use `.\adb.exe` from the Platform-Tools folder if needed. The following selected queries need no root grant.

```sh
adb shell getprop ro.product.model
adb shell getprop ro.product.device
adb shell getprop ro.build.display.id
adb shell getprop ro.build.version.sdk
adb shell getprop ro.product.cpu.abilist
adb shell uname -m
adb shell uname -r
adb shell getenforce
```

Do not infer a specific manager from `su`. A running kernel with KernelSU support does not guarantee that extra kernel modules can be loaded. The app ABI list describes userspace. For the checker normalize kernel `aarch64` to `arm64`. Treat missing results as unknown.

## OnePlus 11

Confirm original variant, current ROM and any ColorOS/OxygenOS conversion. The SM8550 family includes multiple products. Check the exact branch and revision for each of the following sources.

- [OnePlus kernel](https://github.com/OnePlusOSS/android_kernel_oneplus_sm8550)
- [Android common kernel](https://github.com/OnePlusOSS/android_kernel_common_oneplus_sm8550)
- [Vendor modules and device trees](https://github.com/OnePlusOSS/android_kernel_modules_and_devicetree_oneplus_sm8550)

A branch name containing OnePlus 11 is a candidate. Match the build manifest, toolchain, kernel configuration, vendor modules and symbol versions against the actual running build. A custom kernel needs its own maintainer's build outputs. A newer source drop is insufficient evidence. Record unresolved gaps and keep the build in the lab.

## Recover by layer

| Observation | Next decision |
| --- | --- |
| ZIP rejected | Inspect root-level module.prop, ID, manager version, ZIP integrity and install message. Avoid repeated blind installs. |
| Action missing | Verify the manager exposes user actions, module activation state and filename. Check whether this release requires restart. |
| Action fails or readback differs | Stop retries. Check Android user, setting owner, exact path and access policy. Restore a known prior value only if a later writer has not changed it. |
| Missing sysfs entry | Check probe result, bound hardware, lifecycle and selected ABI. A missing device is different from denied access. |
| Invalid module format or unknown symbol | Recheck architecture, release, KMI, exported symbols, CRCs, config and dependencies. Rebuild against the correct SDK or kernel distribution. |
| Signature rejected | Return to the authorized build and signing workflow. Keep signature enforcement enabled. |
| Boot failure after another module | Use the installed manager's documented recovery mode and disable only the known change when possible. Do not relock, erase data or change slots as a guess. |

After an OTA invalidate prior compatibility decisions. Start with fresh identity data. Retest the read path before enabling a write. Monitor for restored defaults or renamed interfaces.
