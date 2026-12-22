# End-to-end virtual driver lab

## Contract

The sample exposes two attributes under `/sys/bus/platform/devices/irfan_pulse/` when the driver has been integrated successfully into a supported lab kernel.

| Attribute | Access | Expected behavior |
| --- | --- | --- |
| count | read-only | Decimal count and a newline, initially zero |
| pulse | owner write-only | Accept exactly one ASCII 1 with an optional newline. Increment once. Return EINVAL otherwise. |

The state belongs to the virtual device and disappears when it is removed. There is no physical actuator, persistent service or hardware write. Each increment uses an atomic operation. Two separate reads around a write are not a transaction across other writers.

## Stages

1. Run the [offline tests](../tests/test_toolkit.py). The simulated action uses a temporary directory. It does not require a rooted phone.
2. Compile the [C source](../examples/driver/irfan_pulse.c) through [Kbuild](kernel.md) against the intended test kernel. Review warnings, exported symbols, configuration and trust requirements.
3. On an authorized test image with the driver present, confirm that count appears and pulse is writable only by its permitted owner. If missing, diagnose registration and policy before proceeding.
4. Run the reviewed [pulse client](../templates/pulse.sh) through a supported manager's Action button. Expect N → N+1 with a single writer. A mismatch requires checking concurrent writers and device reset. Avoid automatic retries after an ambiguous result.
5. In an isolated kernel test, submit an invalid value such as 2 and verify that the write fails and count is unchanged. Run concurrent valid writes with known counts and compare the total. Test device removal while reading. Verify both attributes disappear and inspect kernel diagnostics for warnings.
6. Remove the manager action through the manager. Return the test image to its known-good baseline through the development platform's supported process. Uninstalling a manager ZIP does not remove kernel code.

## Record the result

Record the source revision, kernel build identifier, configuration provenance, toolchain, object SHA-256, manager version, test environment, precondition, expected result, observed result, recovery and gaps. Report compile-only, simulated and physical-device evidence separately.
