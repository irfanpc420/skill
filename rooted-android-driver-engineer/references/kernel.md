# Linux driver development for Android

## Choose a subsystem

Use the kernel's existing subsystem and ABI when possible. For example, a light sensor belongs in IIO, buttons in input, status LEDs in the LED subsystem and battery information in power_supply. A documented existing node can often satisfy the request from userspace. KernelSU module ZIPs are userspace packages. A kernel object is linked against a particular kernel build and requires separate platform integration.

For new hardware obtain the part number, public datasheet revision, board schematic or approved binding, bus owner, regulator sequence, clock, pinctrl, interrupt type and suspend requirements. Resolve whether an existing driver already binds that hardware. Never claim an arbitrary bus address or probe unknown registers from a phone.

## Source to working hardware

1. Write an interface specification with unit, valid range, owner, synchronization, read/write permissions, errors and persistence. For a sensor, define raw-to-physical conversion with signedness, endianness, saturation and scale. Unit-test min, max, zero, malformed and truncated frames in userspace before porting.
2. Implement per-device state. Prefer managed resources and the subsystem's registration API. Acquire dependencies in order, preserve deferred-probe errors and expose interfaces only after initialization. Check error paths after every acquisition.
3. Use a sleepable lock for slow bus transactions. Never sleep under a spinlock or in hard interrupt context. Arrange for a threaded handler when the bus can sleep. Minimize the locked interval and document ordering. Stop new requests before draining queued work during teardown.
4. Model runtime suspend, resume, disconnect and probe failure explicitly. Pair regulator, clock and runtime PM references even on error. Test a failed resume and unbind while a read is active. Managed allocations do not cancel asynchronous callbacks.
5. Follow the vendor tree's Kconfig, Kbuild and binding conventions. For an existing subsystem run its relevant KUnit or selftests and schema checks. Record target-specific changes separately from the portable logic.

## Example build

The [virtual driver](../examples/driver/irfan_pulse.c) uses `platform_create_bundle` to create its own software-only device. It does not require a board overlay. This convenience belongs in the lab. For a hardware driver, bind to an actual declared device using the bus driver's supported match table. Keep the virtual sample separate.

From a disposable copy of [the driver directory](../examples/driver/Kbuild), with KDIR set to an already prepared compatible build tree:

```sh
make -C "$KDIR" M="$PWD" W=1 modules
modinfo ./irfan_pulse.ko
```

For a conventional ARM64 kernel that explicitly supports external Kbuild and LLVM, use its prepared target output tree and pinned toolchain:

```sh
make -C "$KDIR" M="$PWD" ARCH=arm64 LLVM=1 W=1 modules
```

Never substitute the host's uname for the phone target. If the vendor build uses Kleaf, use that release's declared kernel_build and device module targets with the supplied Bazel wrapper. Identify a neighboring working vendor module and match its dependencies, toolchain and distribution rules. Do not invent a target label. Keep build outputs out of the skill directory.

## Android compatibility gates

- Match the board, kernel family and Android KMI generation, compiler, kernel configuration, symbol allowlist, module dependencies and vendor distribution. Check CONFIG_MODULES and the target's module loading and signing policy.
- When CONFIG_MODVERSIONS is enabled, obtain the exact Module.symvers from a complete build. A modules_prepare run alone cannot replace it. Review every modpost warning. Rebuild after a mismatched export instead of editing vermagic or bypassing protection.
- Run [the offline checker](../scripts/driver_check.py) on the uncompressed output. It compares ELF machine type and the release token only. Even an empty mismatch list leaves symbol versions, ABI, signatures and runtime behavior unresolved.
- Integrate through the authorized board build and test image process for an emulator, development board or spare test target. Confirm that the vendor build supports module placement, dependency resolution, signing and an independent rollback route. Do not automatically insert modules or patch partitions from the action ZIP.

See [Linux external modules](https://docs.kernel.org/kbuild/modules.html), [platform drivers](https://docs.kernel.org/driver-api/driver-model/platform.html), [Android kernel builds](https://source.android.com/docs/setup/build/building-kernels) and [Android kernel modules](https://source.android.com/docs/core/architecture/kernel/modules).
