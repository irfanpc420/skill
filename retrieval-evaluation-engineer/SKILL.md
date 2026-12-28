---
name: retrieval-evaluation-engineer
description: "Evaluate RAG retrieval with a local BM25 baseline, supplied semantic rankings, reciprocal rank fusion and graded relevance. Use for diagnosing retrieval regressions by query group."
---

# Retrieval Evaluation Engineer

1. Freeze the document snapshot, chunk identifiers, language segmentation and permission filter. For each query record the actually relevant chunks and graded judgments. Keep an unseen evaluation partition and record unjudged candidates for human review.
2. Produce semantic rankings from the existing authorized index using the same snapshot. Apply access checks before ranking. Never mix results from different tenants to improve recall. Use opaque synthetic IDs for shared reports.
3. Replay the package. Compare per-query lexical ranks and fused ranks before reading aggregate metrics. Inspect the first displaced relevant result for each regression and record why the substitute ranked higher.
4. Isolate retrieval from answer generation. For a missing document, inspect ingestion and filtering. For the right document at a low rank, inspect tokenization, duplicate chunks and weighting. For correct context with a poor answer, test the generator separately.
5. Change one variable and rerun on the frozen evaluation set. Measure latency, context size, source coverage and citation correctness in the real application. Require evidence for each priority group and flag unresolved judgments.

## Run and verify

Start from this skill directory with Python 3.10+. Run `python3 scripts/tool.py examples/case.json` and compare the output with [the operating notes](README.md). Inspect [the implementation](scripts/tool.py) and [boundary tests](tests/test_tool.py) before adapting the approach to a project. Keep private inputs outside the installed package.

Documents map IDs to plain text. Each query carries an id, query string, optional group, grades from 0 to 3 and a ranked list of semantic document IDs. Every query needs a positive judgment. Use k between 1 and 100. No embedding model is invoked.

The lexical baseline applies Unicode NFKC normalization, case folding and word tokenization, then BM25 with k1 = 1.2 and b = 0.75. Fusion combines lists using the sum of 1 / (60 + rank) with a deterministic document ID tie break. Scores include recall at k, reciprocal rank at k and normalized discounted cumulative gain with exponential gain. Unjudged documents receive zero credit.

In the example, top-one nDCG stays at two thirds. Billing improves while cancellation regresses. Increase k to 2. Cancellation recall recovers but its reciprocal rank remains one half. Inspect that distinction before expanding a production context window. This baseline needs language-specific tokenization for segmented scripts and technical identifiers.

Report the user-visible outcome, the exact checks performed, the key evidence and remaining limitations. Clearly distinguish results from the fixture and results from the user's system.

## Inspect displaced results

For each regression, compare `lost_relevant` against the hybrid list. Blindly judge `unjudged` candidates before tuning fusion. An explicit grade zero records a negative judgment. An absent grade still scores zero but remains pending review. Freeze judgments and rerun both rankers at the same cutoff.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Explain the sample cancellation regression. Mark the displaced result's replacement explicitly irrelevant and rerun.

**Expected evidence** · The relevant b drops out of the cutoff. Candidate a moves from unjudged to judged zero with the same score. Preserve per-query evidence.
