# What changed on a small model?

## Version 11 · Agent reliability

We ran [14 new questions](reliability-cases.json) in three cyclic answer orders each on the same local Qwen2.5 0.5B Instruct Q4_K_M model. This is a decision probe. It does not run agent tasks. Each row below covers two questions and six presentations.

| Guide | No guide | [First draft](reliability-first.json) | [Compact guide](reliability-results.json) |
| --- | ---: | ---: | ---: |
| Agent routing | 2 | 3 | 2 |
| Effect journal | 2 | 2 | 4 |
| Telegram delivery | 3 | 3 | 3 |
| Markdown fidelity | 4 | 4 | 4 |
| Context budget | 2 | 2 | 3 |
| Multi-agent scheduler | 4 | 2 | 2 |
| Model routing | 3 | 3 | 4 |
| **Total** | **20/42** | **20/42** | **22/42** |

Compact guides gained seven correct decisions and lost five against the control. Only 3 of 14 items were correct in all rotations with the compact guide, compared with 2 without. The model chose A on 33 control presentations and 23 compact presentations. Rotations are correlated. The first results informed the shorter guides, so this is development evidence. General improvements are unproven. Scheduling regressed. Verify the actual dependency and lock intervals with [the scheduler](../multi-agent-scheduler/README.md) before using a plan.

The [first guide snapshots](reliability-drafts.json) preserve the exact inputs. Both runs use the same weights, tasks and baseline predictions. To reproduce with the runtime below, use fresh paths.

```sh
python3 evaluation/probe.py ../model.gguf --reliability --first --out ../reliability-draft.json
python3 evaluation/probe.py ../model.gguf --reliability --out ../reliability-compact.json
```

The separate `hub.py bind` check supplies file paths deterministically. All 80 example workflows are tested with the resulting argument arrays. This is a host integration check and cannot establish independent model tool selection.

## Version 10 · Five technical guides

A local **Qwen2.5 0.5B Instruct Q4_K_M** run answered 23 of 60 presentations correctly with no guide, 27 with the first drafts and 33 with the final guides. These are 20 questions presented in three answer orders. They cover five selected skills. The comparisons do not establish that an agent completes projects more reliably.

| Skill | No guide | First draft | Final | Added prompt tokens, draft → final |
| --- | ---: | ---: | ---: | ---: |
| API contracts | 5/12 | 5/12 | 6/12 | 337 → 177 |
| Android frames | 4/12 | 5/12 | 5/12 | 364 → 364 |
| Recovery | 5/12 | 5/12 | 7/12 | 349 → 178 |
| Cache usage | 5/12 | 8/12 | 8/12 | 300 → 300 |
| Streaming tools | 4/12 | 4/12 | 7/12 | 314 → 175 |

**Read the failures too.** The model picked A on 48 of 60 presentations without a guide and 39 with the final guides. Only 6 of 20 items were correct across all three rotations with the final guides, compared with zero without. Twelve presentations improved and two regressed. A constant first answer scores 20/60. Position dependence is substantial.

The initial run informed edits to three guides. Detailed procedures moved to their READMEs and the shorter instructions were scored on the same questions. Treat those results as development data. The draft snapshot is separate from the previous GitHub release. The rotations are correlated. No held-out generalization claim or significance test is warranted.

## Can it invoke the tool?

In a [separate generation test](invocations.py) the same model received the CLI usage line, a task with a new filename and a partially completed invocation. It generated just the arguments, up to 36 tokens with greedy decoding. We used one task per skill. Neither condition passed any of the five strict checks. For example, the model omitted the refresh flag or chose a sample filename. Both runs used a fixed Python command prefix. The probe never executes model-generated shell text. Equivalent syntax outside the accepted forms can be marked wrong. See [all responses](invocations.json).

The deterministic `hub.py inspect FILE` route successfully processed these five files in the verification suite when supplied with the real refresh rate for the raw log. That check verifies software behavior. The model has not demonstrated it can choose this route unaided. Bind the selected file and any refresh rate in the host when possible.

## Reproduce

Use Python 3.10+ with [llama-cpp-python 0.3.38](https://pypi.org/project/llama-cpp-python/0.3.38/) in an isolated environment. Supply a trusted local [Qwen GGUF](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/tree/9217f5db79a29953eb74d5343926648285ec7e67) named `qwen2.5-0.5b-instruct-q4_k_m.gguf`. Confirm its SHA-256 matches the result files. No model weights or remote API calls are included. Run from the checkout root with fresh paths.

```sh
python3 evaluation/probe.py ../model.gguf --first --out ../draft.json
python3 evaluation/probe.py ../model.gguf --out ../final.json
python3 evaluation/invocations.py ../model.gguf --out ../calls.json
```

The [decision probe](probe.py) inserts only the relevant SKILL.md into the system message. The model sees one question at a time with three cyclic permutations, without answer labels indicating correctness. The harness selects the highest next-token logit among A, B and C. It reuses the system prefix and drops the previous question. CPU kernels, library versions and prompt format can affect scores. Inspect [questions](cases.json), [first drafts](first-guides.json), [initial results](first.json) and [final results](results.json). Only evaluators should see these files during testing.

The default verification suite checks recorded data, hashes and scoring without loading weights. For a real deployment, use unseen artifacts with your own host, tools and model. Compare paired tasks with independent outcome checks and record failures, tokens, retries and elapsed time using the [full evaluation protocol](../EVALUATION.md).
