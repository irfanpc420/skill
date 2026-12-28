"""Generate tool arguments on unseen filenames. Never run generated code or shell text."""
import argparse
import json
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

if __package__:
    from .probe import ROOT, digest
else:
    from probe import ROOT, digest

CASES = [
    ("api-contract-engineer", "Compare the before and after OpenAPI documents in revision.json.",
     "revision.json", "references.json", ["revision.json"], ("breaking",), 2),
    ("android-frame-engineer", "Analyze the raw framestats file scroll.log with a 120 Hz fallback.",
     "scroll.log", None, ["scroll.log", "--raw", "--hz", "120"], ("windows", 0, "late"), 1),
    ("agent-recovery-engineer", "Run the disposable crash matrix configured in restart.json.",
     "restart.json", "case.json", ["restart.json"], ("verified_policies",), ["idempotent"]),
    ("llm-cache-engineer", "Measure cache reuse from the completed response in route.json.",
     "route.json", None, ["route.json"], ("total", "reuse_fraction"), 0.25),
    ("streaming-tool-engineer", "Count calls in private.sse without creating an arguments file.",
     "private.sse", "stream.sse", ["private.sse"], ("calls_per_choice",), [2]),
]


def accepted(text, args):
    try:
        words = shlex.split(text)
    except ValueError:
        return False
    if len(args) == 1:
        return words == args
    # The raw log can precede, follow or sit between the two complete options.
    import itertools
    groups = [[args[0]], args[1:2], args[2:]]
    return any(words == sum(order, []) for order in itertools.permutations(groups))


def execute(folder, command, args, path, expected):
    # Only the hard-coded tool and fixture arguments cross the process boundary.
    result = subprocess.run(command + args, cwd=folder, capture_output=True, text=True,
                            timeout=30, check=True)
    value = json.loads(result.stdout)
    for key in path:
        value = value[key]
    if value != expected:
        raise ValueError("Unexpected tool result")
    return value


def fixture(target, src, example):
    filename = target.name

    if example:
        target.write_bytes((src / "examples" / example).read_bytes())
    elif filename == "scroll.log":
        target.write_text("---PROFILEDATA---\nFlags,IntendedVsync,FrameCompleted\n"
                          "0,1000000000,1010000000\n---PROFILEDATA---\n", encoding="utf-8")
    else:
        target.write_text('{"usage":{"prompt_tokens":80,'
                          '"prompt_tokens_details":{"cached_tokens":20}}}', encoding="utf-8")


def measure(model):
    rows = []
    for name, task, filename, example, args, path, expected in CASES:
        src = ROOT / name
        command = [sys.executable, "-B", str(src / "scripts/tool.py")]
        usage = subprocess.check_output(command + ["--help"], text=True).splitlines()[0]
        guide = (src / "SKILL.md").read_text(encoding="utf-8")
        row = {"skill": name, "usage": usage, "guide_sha256": digest(src / "SKILL.md")}
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / filename
            fixture(target, src, example)
            for mode, content in (("without", ""), ("with", guide)):
                system = "Complete a Python CLI invocation. Output just the missing arguments on one line."
                prompt = (f"<|im_start|>system\n{system}\n{content}<|im_end|>\n"
                          f"<|im_start|>user\n{usage}\n{task}<|im_end|>\n"
                          "<|im_start|>assistant\npython3 scripts/tool.py ")
                tokens = model.tokenize(prompt.encode(), add_bos=False, special=True)
                generation = model(tokens, max_tokens=36, temperature=0, stop=["\n", "<|im_end|>"])
                text = generation["choices"][0]["text"].strip()
                ok = accepted(text, args)
                row[mode] = dict(arguments=text, accepted=ok,
                                 verified=execute(tmp, command, args, path, expected) if ok else None)
        rows.append(row)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    import llama_cpp
    model = llama_cpp.Llama(model_path=str(args.model), n_ctx=2048, n_threads=2, n_threads_batch=2,
                            n_batch=512, n_gpu_layers=0, seed=42, verbose=False)
    data = dict(model_sha256=digest(args.model), runtime=llama_cpp.__version__, rows=measure(model))
    with args.out.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
