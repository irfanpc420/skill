"""Offline next-action probe for Qwen2.5 Instruct via llama-cpp-python."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent


def digest(path):
    with path.open("rb") as stream:
        h = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1048576), b""):
            h.update(chunk)
        return h.hexdigest()


def render(guide, task, options):
    system = "You are a software engineer. Choose the best action. Reply with one letter A, B or C."
    if guide:
        system += "\n\n" + guide
    choices = "\n".join(f"{key}. {label}" for key, label in zip("ABC", options))
    return (f"<|im_start|>system\n{system}<|im_end|>\n"
            f"<|im_start|>user\n{task}\n{choices}<|im_end|>\n"
            "<|im_start|>assistant\n")


def trials(tasks):
    for name, items in tasks.items():
        for number, (task, *choices) in enumerate(items, 1):
            if len(set(choices)) != 3 or len(choices) != 3:
                raise ValueError("Expected three distinct choices")
            for offset in range(3):
                yield name, number, task, choices[offset:] + choices[:offset], "ABC"[-offset]


def evaluate(predict, tasks, guides):
    items = list(trials(tasks))
    rows = [dict(skill=name, item=number, correct=correct)
            for name, number, _, _, correct in items]
    for mode in ("without", "with"):
        for row, (name, _, task, choices, _) in zip(rows, items):
            guide = guides[name] if mode == "with" else ""
            response, tokens = predict(render(guide, task, choices))
            row[mode] = response
            row[mode+"_tokens"] = tokens
    return rows


def summarize(rows):
    result = {}
    for row in rows:
        group = result.setdefault(row["skill"], dict(n=0, without=0, with_skill=0, gained=0, lost=0))
        group["n"] += 1
        a, b = (row[mode] == row["correct"] for mode in ("without", "with"))
        group["without"] += a
        group["with_skill"] += b
        group["gained"] += b and not a
        group["lost"] += a and not b
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path, help="Local Qwen2.5 Instruct GGUF")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--reliability", action="store_true", help="Use the seven v11 reliability guides")
    parser.add_argument("--first", action="store_true", help="Use the initial instruction snapshot")
    args = parser.parse_args()
    import llama_cpp
    import numpy as np
    snapshot = "reliability-drafts.json" if args.reliability else "first-guides.json"
    path = HERE / ("reliability-cases.json" if args.reliability else "cases.json")
    tasks = json.loads(path.read_text(encoding="utf-8"))
    llm = llama_cpp.Llama(model_path=str(args.model), n_ctx=2048, n_batch=512, n_threads=2,
                          n_threads_batch=2, seed=42, verbose=False, n_gpu_layers=0)
    letters = [llm.tokenize(k.encode(), add_bos=False) for k in "ABC"]
    if not all(len(x) == 1 for x in letters):
        raise ValueError("Expected single-token labels")
    indices = [x[0] for x in letters]
    active, prefix = None, 0

    def predict(prompt):
        # Reuse only the shared system text. Never include a previous task or reply.
        nonlocal active, prefix
        system, question = prompt.split("<|im_start|>user\n")
        if system != active:
            llm.reset()
            llm.eval(llm.tokenize(system.encode(), add_bos=False, special=True))
            active, prefix = system, llm.n_tokens
        else:
            # llama-cpp-python eval drops the KV suffix from n_tokens onwards.
            llm.n_tokens = prefix
        suffix = llm.tokenize(("<|im_start|>user\n" + question).encode(), add_bos=False, special=True)
        if llm.n_tokens + len(suffix) >= llm.n_ctx():
            raise ValueError("Exceeded the prompt budget")
        llm.eval(suffix)
        scores = np.ctypeslib.as_array(llm._ctx.get_logits(), shape=(llm.n_vocab(),))[indices]
        if not np.isfinite(scores).all():
            raise ValueError("Invalid scores")
        return "ABC"[int(np.argmax(scores))], int(llm.n_tokens)

    guides = (json.loads((HERE / snapshot).read_text(encoding="utf-8")) if args.first else
              {name: (ROOT / name / "SKILL.md").read_text(encoding="utf-8") for name in tasks})
    rows = evaluate(predict, tasks, guides)
    report = dict(runtime=llama_cpp.__version__, model_sha256=digest(args.model),
                  cases_sha256=digest(path), guides={name: hashlib.sha256(guides[name].encode()).hexdigest() for name in tasks},
                  summary=summarize(rows), rows=rows)
    with args.out.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    print(json.dumps(report["summary"], indent=2))


if __name__ == "__main__":
    main()
