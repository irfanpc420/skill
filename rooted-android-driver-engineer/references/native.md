# Native helpers and app integration

Use a native helper for structured parsing, a documented binary interface or a computation too expensive for shell. Keep ordinary app rendering and networking outside privileged code. Start with a host-testable library that receives bytes and returns a typed result.

## Example contract for an existing sensor

- Define a read-only `snapshot` operation with a fixed internal resource, timeout, byte limit and unit. Accept an explicit small enum for the sensor. Never accept a pathname, shell expression, raw address or caller-defined ioctl request.
- Use documented framework APIs when they cover the use case. Otherwise use the specific kernel ABI under its documented ownership. Resolve the legitimate device instance by subsystem identity. Verify the expected type and reject unexpected paths. Stop on permission failure.
- For a fixed record, validate the total size before reading fields. Decode bytes explicitly so alignment and endianness are deterministic. For a signed little-endian 16-bit sample in tenths of a degree, bytes FA 00 represent 25.0 °C and F6 FF represent −1.0 °C. Use this only for a device whose contract defines that format.
- Return a versioned response with status, unit, value and sample time. Preserve missing values as unknown. Differentiate no device, unsupported firmware, denied access, interrupted operation and malformed data. Bound retries and timeouts.

## Toolchain and verification

Use the pinned Android NDK and project's minimum API. From a helper project with a reviewed CMakeLists.txt, configured ANDROID_NDK_HOME and a target that supports API 26:

```sh
cmake -S . -B build/android-arm64 -DCMAKE_TOOLCHAIN_FILE="$ANDROID_NDK_HOME/build/cmake/android.toolchain.cmake" -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-26
cmake --build build/android-arm64
```

Match the userspace ABI separately from the kernel ABI. Treat the resulting executable and the module ZIP as separate artifacts until a reviewed integration includes the correct binary and permissions. The included two-file packager excludes native binaries.

Test invalid sizes, short reads, out-of-range values, simultaneous callers and a device disappearing mid-operation. For a companion app, keep privileges behind a minimal typed interface. Use Android caller identity, enforce a narrow permission and avoid exported components unless intentionally required. Do not expose root to an embedded browser or unauthenticated socket. A manager's Action button is often sufficient for an occasional task.
