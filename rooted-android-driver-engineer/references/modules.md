# Manager module engineering

## Compatibility baseline

The samples use only a root-level `module.prop` and user-triggered `action.sh`. Upstream references for the action mechanism and install layout:

- KernelSU Next [action implementation](https://github.com/KernelSU-Next/KernelSU-Next/blob/v3.4.2/userspace/ksud/src/module.rs) and [installer](https://github.com/KernelSU-Next/KernelSU-Next/blob/v3.4.2/userspace/ksud/src/installer.sh)
- KernelSU [module guide](https://github.com/tiann/KernelSU/blob/v3.3.2/website/docs/guide/module.md) and [installer](https://github.com/tiann/KernelSU/blob/v3.3.2/userspace/ksud/src/installer.sh)

Recheck the installed release when behavior differs. Verify [Magisk](https://topjohnwu.github.io/Magisk/guides.html) or [APatch](https://apatch.dev/) independently before promising compatibility. Never install an additional root manager to test the same ZIP. An action without a system overlay avoids mount-provider dependencies.

## From requested feature to a ZIP

1. Specify an observable acceptance test. For example, “Press Action once and print current CPU policy frequency in kHz, retaining unknown when absent.” Determine whether Android already exposes the value. Never assume policy numbers correspond to particular cores.
2. In a working copy create a new lowercase profile with a unique ID. Copy a relevant [snapshot](../templates/diagnostics.sh), [setting](../templates/touch.sh) or [driver client](../templates/pulse.sh). Add the profile and English description in [the packager](../scripts/module_tool.py). Change the project prefix and increment versionCode on release. Keep profile keys constant in source.
3. Use an Android shell shebang, LF endings and quoted arguments. Assume no current directory. Avoid host-specific binaries, Bash arrays, network downloads, eval and arbitrary arguments. Do not source external configuration as shell. Bound output and handle missing interfaces explicitly.
4. For modifications use read → validate → compare → write → readback. Separate owned state from device state. On conflict stop instead of overwriting a newer value. Only use an automatic rollback if the current value still equals your own write and the original value is known.
5. Build and verify with the commands in [README](../README.md). The verifier compares exact bytes to a freshly generated archive from the local template. It establishes reproducibility against that source. Review the source independently. The tool does not sign archives.
6. After consent use the matching manager's Modules screen, choose Install from storage and select only the intended action ZIP. Review the installer result. Follow any restart prompt only with authorization. Run Action once and compare output. Restore changed settings first, then disable or remove the module through the manager.

## Test matrix

Cover missing utility, unreadable node, unexpected unit, cancelled operation, two taps, concurrent user switch, manager update and reboot. Test a new module in isolation before combining modules. A mock should emulate both a nonzero command result and a zero exit with unexpected output.

The Show taps action changes the Android **system** setting for the current foreground user. The prior value must be an explicit 0 or 1. For a missing value the sample exits unchanged. The setting can persist after module removal. Restore the old value through Developer options → Show taps for the same user. Do not enable it during sensitive screen recordings.
