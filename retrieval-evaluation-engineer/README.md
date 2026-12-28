# Retrieval Evaluation Engineer

Evaluate RAG retrieval with a local BM25 baseline, supplied semantic rankings, reciprocal rank fusion and graded relevance. Use for diagnosing retrieval regressions by query group.

> $retrieval-evaluation-engineer Compare the current retriever with a hybrid candidate, identify lost answers by group and verify one targeted improvement.

## Run the example

Use Python 3.10+ from this folder. On Windows use `py -3` in place of `python3`. The tool and tests use only the standard library.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## How to read the result

Documents map IDs to plain text. Each query carries an id, query string, optional group, grades from 0 to 3 and a ranked list of semantic document IDs. Every query needs a positive judgment. Use k between 1 and 100. No embedding model is invoked.

The lexical baseline applies Unicode NFKC normalization, case folding and word tokenization, then BM25 with k1 = 1.2 and b = 0.75. Fusion combines lists using the sum of 1 / (60 + rank) with a deterministic document ID tie break. Scores include recall at k, reciprocal rank at k and normalized discounted cumulative gain with exponential gain. Unjudged documents receive zero credit.

In the example, top-one nDCG stays at two thirds. Billing improves while cancellation regresses. Increase k to 2. Cancellation recall recovers but its reciprocal rank remains one half. Inspect that distinction before expanding a production context window. This baseline needs language-specific tokenization for segmented scripts and technical identifiers.

## Install

Keep the folder intact. Use `~/.agents/skills/retrieval-evaluation-engineer` for Codex, `~/.claude/skills/retrieval-evaluation-engineer` for Claude Code or the active Hermes profile's skills directory. In other agents with file and terminal access, open this directory and ask the agent to follow SKILL.md. Run private captures in your own workspace.

[Agent instructions](SKILL.md) · [Hybrid ranking replay](examples/case.json) · [Tool](scripts/tool.py) · [Tests](tests/test_tool.py) · [License](LICENSE)
