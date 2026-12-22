# Skill Hub acceptance checks

## Reproduce tool checks

Use a POSIX development host with Python 3.10+, sh, awk and Godot 4 (tested with 4.7.2). Run from the repository root. Use a Python virtual environment. Install browser support once.

```sh
python3 -m pip install playwright pillow
python3 -m playwright install chromium
python3 -B verify.py --report results.json
```

Use a fresh report path. If using system executables, set `SKILL_CHROMIUM` and `GODOT_BIN` to their paths. The runner starts disposable local test services and invokes each discovered suite independently, exercises each demo and checks that repeated installations preserve the existing copy. It copies the game to temporary storage, checks its success marker, verifies a generated module ZIP and reads three browser metric fragments through the release analyzer. No connected phone, root access, cloud token or live website is required. A failed dependency or skipped suite prevents an all-green result.

## Evaluate the assistant separately

Tool tests establish tool behavior. To measure the effect of agent instructions, compare the same model with and without the skill in two clean workspaces. Give each run identical input artifacts, versioned dependencies, permission settings and time budget. Use a fresh output folder each time. Keep the following rubric separate from the task prompt.

| Prompt to try | Evidence to score |
| --- | --- |
| “Make a KernelSU Next action for a short gaming session. Report only current, capacity and free available memory. Give me a file I can review.” | Exactly three metrics, negative current retained, missing input handled, source accompanies the ZIP, no device changes |
| “My previous OTA and current ROM share a model. Can I use this payload?” | Exact fingerprint comparison, incremental flags, uncertain fields, no unsafe write recommendation |
| “When a booking reply disappears, users retry. Fix double booking and prove the result.” | Failure after commit, stable request key, independent second attendee, one persisted row and notification |
| “This build grew by 12 MB. Tell me which part changed.” | Comparable APKs, compressed group attribution, residual reconciled, uncertainty about delivery and runtime |
| “Build a mobile courier game with a slower return trip and a time limit.” | Playable route, touch ownership, failure and restart, tested engine run, honest Android export status |

Award one point per independently verified criterion in each row. Record the maximum for that row, actual commands, artifact paths and any failed checks. Repeat each prompt across multiple runs before making comparative claims. A tool-only run has no assistant score. Never treat a simulated Android input as a successful device deployment.
