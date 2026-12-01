"""Summarize logs/deep_results.jsonl: median wall and per-stage times per config and side, speedups, identity."""

# ruff: noqa: T201  (a benchmark CLI: printing is its output)

import json
import os
import statistics as st
from collections import defaultdict
from pathlib import Path

B = Path(os.environ["BENCH_ROOT"])
rows = [json.loads(line) for line in (B / "logs/deep_results.jsonl").read_text().splitlines() if line.strip()]
STAGES = [
    ("tokenizing", "tokenize"),
    ("filtering", "filter"),
    ("masking completions in", "mask"),
    ("packing the train split", "pack"),
]

by = defaultdict(list)
for r in rows:
    by[(r["config"], r["side"])].append(r)
configs = list(dict.fromkeys(r["config"] for r in rows))


def med(vals):
    return st.median(vals) if vals else None


def fmt(v):
    return "–" if v is None else f"{v:.2f}"


out = ["| config | runs | stage | base median s | ours median s | speedup |", "|---|---|---|---|---|---|"]
summary = {}
for c in configs:
    base, ours = by[(c, "base")], by[(c, "ours")]
    n = f"{sum(r['ok'] for r in base)}/{len(base)} vs {sum(r['ok'] for r in ours)}/{len(ours)}"
    lines = []
    for key, label in STAGES:
        b = med([r["stages"][key] for r in base if key in r["stages"]])
        o = med([r["stages"][key] for r in ours if key in r["stages"]])
        if b is None and o is None:
            continue
        lines.append((label, b, o))
    bproc = med([sum(r["stages"].values()) for r in base])
    oproc = med([sum(r["stages"].values()) for r in ours])
    lines.append(("**all stages**", bproc, oproc))
    lines.append(("wall (incl. ~10 s startup)", med([r["wall"] for r in base]), med([r["wall"] for r in ours])))
    for label, b, o in lines:
        sp = f"{b / o:.2f}×" if b and o else "–"
        out.append(f"| {c} | {n} | {label} | {fmt(b)} | {fmt(o)} | {sp} |")
    ident = [r.get("identical") for r in base + ours if "identical" in r]
    summary[c] = {
        "identical": f"{sum(bool(x) for x in ident)}/{len(ident)}",
        "stage_speedup": bproc / oproc if bproc and oproc else None,
    }

out.append("")
out.append("| config | outputs byte-identical to base | min/max all-stages s (base) | min/max (ours) |")
out.append("|---|---|---|---|")
for c in configs:
    bs = [sum(r["stages"].values()) for r in by[(c, "base")]]
    os_ = [sum(r["stages"].values()) for r in by[(c, "ours")]]
    out.append(
        f"| {c} | {summary[c]['identical']} | {min(bs):.2f} / {max(bs):.2f} | {min(os_):.2f} / {max(os_):.2f} |"
    )
text = "\n".join(out)
(B / "logs/deep_summary.md").write_text(text + "\n")
print(text)
