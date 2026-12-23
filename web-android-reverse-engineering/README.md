# Web & Android Reverse Engineering

An English-language skill for reconstructing behavior from authorized release artifacts. It combines offline Python tools with procedures for tracing browser state, investigating Android crashes, comparing builds and documenting hybrid app behavior.

[Agent instructions](SKILL.md) · [Web](references/web.md) · [Android](references/android.md) · [Hybrid apps](references/hybrid.md) · [Evidence](references/evidence.md) · [Report template](templates/report.md)

## Release attribution

Run `python3 scripts/apk_delta.py before.apk after.apk` on two authorized, equivalent APKs. The [tool](scripts/apk_delta.py) ranks the 15 largest changed entries by absolute compressed delta, groups bytes by type and separates ZIP overhead, alignment and signing block changes as a combined residual. Entry matching uses path, CRC, method and sizes. It is a size analysis, not an integrity check. Filenames stay hidden unless you explicitly pass `--show-paths`. Keep that report private.

The source-map reader now handles one level of embedded, ordered indexed maps. It adjusts the column offset only on the section's first line. External section URLs and nested sections are unsupported. A section-relative index needs the section number to identify its source.

## Install

Extract the [Skill Hub ZIP](https://github.com/irfanpc420/skill/archive/refs/heads/main.zip). Copy the complete `web-android-reverse-engineering` folder into your agent's skills directory. For the default Hermes profile use `~/.hermes/skills/web-android-reverse-engineering/`. Start a fresh session and ask for the skill by name.

The [command-line analyzer](scripts/analyze.py) uses Python 3.10+ and the standard library. No phone, APK installation or internet connection is needed for the labs. Run commands from this skill folder. On Windows substitute `py -3` for `python3`. Android Studio, Retrace and NDK tools are optional for deeper analysis of your own builds.

## Run the labs

### 1. Recover a JavaScript position

```sh
python3 scripts/analyze.py map examples/profile.map 1 10
```

The [sample map](examples/profile.map) resolves to `Save.ts`, line 1, column 4. The generated segment starts at column 8. The `exact` field is false. Try `2 5` to see a deliberately unmapped region. Input lines start at 1, columns at 0.

### 2. Compare browser captures

```sh
python3 scripts/analyze.py har examples/before.har --compare examples/after.har
```

The [first capture](examples/before.har) and [second capture](examples/after.har) are synthetic HAR fragments. Known body sizes increase by 19,400 bytes. Compare coverage, status classes and request durations. No HTTP requests are replayed.

### 3. Compare Android builds

```sh
python3 examples/make_samples.py samples
python3 scripts/analyze.py apk samples/demo-1.apk --compare samples/demo-2.apk
```

The [fixture generator](examples/make_samples.py) requires a new output directory. It creates non-installable ZIP fixtures with minimal binary XML and DEX tables. Expected findings include a target SDK change from 34 to 35, one extra activity declaration and one additional method ID. For a real build, replace the paths with equivalent APKs you are authorized to examine.

### 4. Run the test suite

```sh
python3 -m unittest discover -s tests -v
```

[Tests](tests/test_analysis.py) cover source mapping, invalid inputs, private HAR fields, aggregate differences, Android binary string encodings and DEX bounds. They use synthetic data.

## Interpret the output

Each JSON report contains a format version, artifact type, SHA-256 and extracted facts. Comparisons include both reports and changed fields. Numeric deltas are the second value minus the first. Exit code 0 means processing completed, including valid unmapped positions. Exit code 2 means invalid arguments, an unsupported format or an input error.

| Reader | Scope | Limits |
| --- | --- | --- |
| [Web](scripts/web.py) | Regular and inline indexed source maps v3, aggregate HAR timing | 32 MiB per JSON input. No external sections or end-to-end load measurement |
| [Android](scripts/android.py) | Selected compiled manifest fields, declaration counts, standard DEX 035 and 037–040 headers, packaged ABIs and uncompressed groups | 512 MiB APK, 4 MiB manifest, up to 60,000 entries and 128 DEX files. No AAB decoding, signature validation, resource resolution or full bytecode decompilation |

Use trusted, authorized files and an isolated environment with resource limits for unfamiliar inputs. The readers do not execute package code or extract ZIP contents to disk. These limits do not guarantee safety for malicious files. Keep raw captures, maps, package names, local paths and reports private. Do not commit real artifacts to this hub.

## Example requests

- “Trace this minified exception with our release map. Explain how certain the source location is.”
- “Compare our two APKs and separate size changes due to ABI packaging from DEX growth.”
- “Our WebView says a draft was saved but it disappears on rotation. Design a local test that separates persistence from UI restoration.”

## Explain native library growth

For authorized builds, compare `native_packed_by_abi` within the lib group. A universal build replacing one ABI with another can have zero net growth while device coverage changes. Recheck equivalent splits and build variants. The ABI histogram is a subset of the packed totals. Count it once. Unrecognized native directories are grouped under other to keep names private.

[MIT License](LICENSE)
