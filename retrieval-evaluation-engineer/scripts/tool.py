"""Compare lexical and hybrid search on judged queries with rank fusion and slice metrics."""
from collections import Counter
import math
import re
from statistics import fmean
import unicodedata


def tokens(text):
    return re.findall(r"\w+", unicodedata.normalize("NFKC", text).casefold())


def metrics(ids, grades, k):
    selected = ids[:k]
    relevant = {key for key, grade in grades.items() if grade > 0}
    gains = [grades.get(d, 0) for d in selected]

    def dcg(values):
        return sum((2**v-1)/math.log2(rank+2) for rank, v in enumerate(values))

    ideal = sorted(grades.values(), reverse=True)[:k]
    first = next((i for i, d in enumerate(selected, 1) if d in relevant), None)
    return dict(recall=len(relevant.intersection(selected))/len(relevant),
                reciprocal_rank=1/first if first else 0, ndcg=dcg(gains)/dcg(ideal))


def run(case):
    docs, queries, k = case["documents"], case["queries"], case["k"]
    if (type(k) is not int or not 1 <= k <= 100 or not isinstance(docs, dict)
            or not docs or not isinstance(queries, list) or not queries):
        raise ValueError("Invalid benchmark")
    bags = {d: Counter(tokens(text)) for d, text in docs.items()}
    lengths = {d: sum(bag.values()) for d, bag in bags.items()}
    average = fmean(lengths.values()) or 1
    freq = Counter(word for bag in bags.values() for word in bag)
    rows, seen = [], set()
    for q in queries:
        name, grades, dense = q["id"], q["grades"], q["semantic"]
        if (not isinstance(name, str) or name in seen or not isinstance(dense, list)
                or len(set(dense)) != len(dense) or set(dense)-docs.keys() or grades.keys()-docs.keys()
                or not any(grades.values()) or any(type(v) is not int or not 0 <= v <= 3 for v in grades.values())):
            raise ValueError("Check query IDs, ranking and judgments")
        seen.add(name)
        terms = sorted(set(tokens(q["query"])))
        scores = {}
        for d, bag in bags.items():
            norm = 1.2*(.25+.75*lengths[d]/average)
            scores[d] = sum(math.log1p((len(docs)-freq[t]+.5)/(freq[t]+.5))
                            *bag[t]*2.2/(bag[t]+norm) for t in terms if bag[t])
        lexical = sorted((d for d in docs if scores[d]), key=lambda d: (-scores[d], d))
        fused = Counter()
        for ranking in (lexical, dense):
            for rank, d in enumerate(ranking, 1):
                fused[d] += 1/(60+rank)
        hybrid = sorted(fused, key=lambda d: (-fused[d], d))
        before, after = [metrics(r, grades, k) for r in (lexical, hybrid)]
        relevant = {d for d, grade in grades.items() if grade}
        lost = sorted((set(lexical[:k]) - set(hybrid[:k])) & relevant)
        unjudged = [d for d in hybrid[:k] if d not in grades]
        rows.append(dict(lost_relevant=lost, unjudged=unjudged, id=name, group=q.get("group", "default"), lexical=lexical[:k],
                         hybrid=hybrid[:k], before=before, after=after,
                         delta_ndcg=after["ndcg"]-before["ndcg"]))

    def summary(group):
        return {side: {metric: fmean(row[side][metric] for row in group)
                       for metric in ("ndcg", "recall", "reciprocal_rank")} for side in ("before", "after")}

    groups = {g: summary([r for r in rows if r["group"] == g]) for g in sorted({r["group"] for r in rows})}
    return dict(k=k, overall=summary(rows), groups=groups, queries=rows,
                regressions=[r["id"] for r in rows if r["delta_ndcg"] < -1e-12])


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)

    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        result = run(case)

        print(json.dumps(result, indent=2, allow_nan=False))
    except (KeyError, TypeError, ValueError, OSError, AttributeError, OverflowError, IndexError) as exc:
        if isinstance(exc, KeyError):
            detail = f"Missing key {exc}"
        elif isinstance(exc, FileExistsError):
            detail = "Output exists. Choose a new path"
        elif isinstance(exc, OSError):
            detail = exc.strerror or "File access failed"
        else:
            detail = str(exc) or "Check the input structure"
        clean = "".join(c if c.isprintable() else " " for c in detail)
        parser.error(f"{type(exc).__name__}: {clean[:240]}")


if __name__ == "__main__":
    main()
