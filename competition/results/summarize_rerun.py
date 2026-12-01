"""Median wall and stage seconds per side for each rerun_<label>.jsonl next to this file."""

# ruff: noqa: T201  (a benchmark CLI: printing is its output)

import json
import statistics as st
from pathlib import Path

for path in sorted(Path(__file__).parent.glob("rerun_*.jsonl")):
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    print(f"## {path.stem}")
    for metric in (
        "wall",
        "all stages",
        "tokenizing",
        "filtering",
        "masking completions in",
        "packing the train split",
    ):
        meds = {}
        for side in ("base", "ours"):
            vals = [
                r["wall"]
                if metric == "wall"
                else sum(r["stages"].values())
                if metric == "all stages"
                else r["stages"].get(metric, 0)
                for r in rows
                if r["side"] == side and r["ok"]
            ]
            meds[side] = (st.median(vals), min(vals), max(vals), len(vals)) if vals else None
        b, o = meds["base"], meds["ours"]
        if b and o:
            print(
                f"{metric:26s} base {b[0]:7.2f} [{b[1]:.2f}-{b[2]:.2f}] n={b[3]}  ours {o[0]:7.2f} [{o[1]:.2f}-{o[2]:.2f}] n={o[3]}  {b[0] / o[0]:.2f}x"
            )
    ident = [r["identical"] for r in rows if "identical" in r]
    print(f"identical {sum(ident)}/{len(ident)}; ok {sum(r['ok'] for r in rows)}/{len(rows)}\n")
