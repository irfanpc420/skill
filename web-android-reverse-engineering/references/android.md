# Reconstruct an Android release

## Establish artifact identity

Record package ID, version code, variant, delivery channel, device API, ABI, language, density and whether the file is a universal APK or one split. Preserve the exact APK, build log, source revision, release mapping and native symbol archive together. A base split alone may omit code, translations and native libraries. Compare equivalent delivery sets. Use the team's original AAB with Android Studio for bundle analysis.

The [offline reader](../scripts/android.py) opens the local ZIP without extracting its entries. It reads the compiled XML string pool, selected manifest start elements and ordinary DEX header tables. For higher confidence, compare against [Android Studio APK Analyzer](https://developer.android.com/studio/debug/apk-analyzer) and the [SDK command line](https://developer.android.com/tools/apkanalyzer). Use these commands with a real authorized release APK, not the synthetic parser fixtures.

```sh
apkanalyzer apk summary release.apk
apkanalyzer manifest min-sdk release.apk
apkanalyzer manifest target-sdk release.apk
apkanalyzer dex list release.apk
apkanalyzer dex references release.apk
```

### Read the diff correctly

| Finding | What it supports | Cross-check |
| --- | --- | --- |
| New activity declaration | Packaging changed | Compare the release variant's merged manifest and manifest merger report |
| Higher target SDK | Different platform compatibility rules may apply | Reproduce the exact user journey on matching API levels |
| Additional DEX method IDs | The reference table changed | Compare dependency lockfiles and shrinker outputs |
| Additional native ABI | More architecture-specific files are present | Compare equivalent splits and actual delivered size |
| Larger resources | More uncompressed resource bytes | Inspect density qualifiers, translations, duplicate assets and compressed size |

A declared permission does not prove use. A method ID can reference a method defined elsewhere. Counting all method IDs across DEX files can count the same method more than once. An ABI directory does not establish that the library loaded. The parser reports selected attributes by local name and does not resolve resource references or evaluate signatures. Validate questionable metadata against the SDK.

## Reconstruct a crash

1. Retain the exception type, causal chain, app build and a redacted stack. Strip personal values from messages locally. Start with the deepest relevant cause and the first frame belonging to the application.
2. If R8 shortened names, use the release's exact `mapping.txt`. With [Android Retrace](https://developer.android.com/tools/retrace), run `retrace mapping.txt stacktrace.txt` locally. Record all plausible inline frames. A line shared by several inlined methods may have multiple interpretations.
3. In the source revision, trace the failing receiver or argument back to its creation. Make a table of possible values before and after rotation, process recreation, offline resume and schema upgrade. Check the view lifecycle separately from the lifetime of its model.
4. For a native tombstone, first match ABI and build ID to the team's unstripped symbols. Use [ndk-stack](https://developer.android.com/ndk/guides/ndk-stack) with `ndk-stack -sym symbols/arm64-v8a -dump crash.txt` when that is the matching symbol directory. If symbols are missing, report the module and unresolved position. Avoid invented function names.
5. Convert the suspect transition into a small test in the owner's project. Compare debug and release-like builds with identical data. Keep optimizations and runtime API differences visible in the conclusion.

## Read compiled behavior with missing source

Use authorized code views in Android Studio to compare the relevant method signature, branch conditions and return paths against a local source hypothesis. Draw only the blocks needed for the symptom. Give each block a stable label and record the incoming condition, state read, state written and outgoing edge. Preserve exception and cancellation paths. Kotlin synthetic accessors, default-argument methods and coroutine resume branches can make one logical action appear multiple times.

For a suspend function, separate initial entry, suspension, resume, cancellation and error. A resumed branch does not imply a second network request. Match a local test trace to the branch table. Decompiled pseudocode cannot recover exact source formatting, comments or every original type. Use owner-provided symbols for unresolved frames.

## Verify a lifecycle hypothesis

For a draft that disappears, use a test account in an emulator and enter synthetic text. Compare a normal return, configuration change, activity recreation and process recreation as separate tests. Record whether the draft survives navigation, what the model contains and whether durable storage was updated. A ViewModel can survive a configuration change while a process restart removes its memory. A force stop and a low-memory restart have different semantics. Choose saved state or durable local storage according to the product's retention promise.

Inspect [Android saved state guidance](https://developer.android.com/topic/libraries/architecture/saving-states) before changing persistence. Close with a test for cancellation, restoration, and removal of stale drafts after successful submission.
