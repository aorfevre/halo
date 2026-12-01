"""A/B of the manifest's exact run.command: base vs ours, alternating, wall + Halo stage times + byte identity.
usage: rerun_ab.py <repeats> <label> <input>   (input replaces the --input of the command, for the scale point)"""

# ruff: noqa: T201  (a benchmark CLI: printing is its output)

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

B = Path(os.environ.get("BENCH_ROOT", "/work/bench"))
REPOS = {
    "base": Path(os.environ.get("BASE_REPO", "/work/base")),
    "ours": Path(os.environ.get("OURS_REPO", "/work/ours")),
}
repeats, label, inp = int(sys.argv[1]), sys.argv[2], sys.argv[3]
CMD = (
    "python scripts/before_training/prepare_dataset.py --input '{inp}' --output /tmp/halo-bake --overwrite "
    "--model_name_or_path Qwen/Qwen3-0.6B --max_length 4096 --num_proc 8 --tokenizer_backend gigatoken "
    "--pack_sequences --mode chat --conversation_field messages --train_on_completions_only "
    "--assistant_message_template $'<|im_start|>assistant\\n'"
)
STAGE = re.compile(r"(\d\d:\d\d:\d\d),(\d+) INFO \[(.+?)\] Main \(rank 0\)(\.\.\.| completed)")
out_jsonl = B / "logs" / f"rerun_{label}.jsonl"
out_jsonl.unlink(missing_ok=True)


def stage_times(text: str) -> dict[str, float]:
    starts, out = {}, {}
    for h, ms, name, kind in STAGE.findall(text):
        hh, mm, ss = map(int, h.split(":"))
        t = hh * 3600 + mm * 60 + ss + int(ms) / 1000
        key = re.sub(r" (train|test)$", "", name.split("(")[-1].rstrip(")")) if "(" in name else name
        if kind == "...":
            starts[key] = t
        else:
            out[key] = round(out.get(key, 0) + t - starts.pop(key), 3)
    return out


cmd = CMD.format(inp=inp)
print("command:", cmd, flush=True)
for rep in range(repeats):
    order = ["base", "ours"] if rep % 2 == 0 else ["ours", "base"]
    for side in order:
        t0 = time.perf_counter()
        p = subprocess.run(
            ["bash", "-c", cmd],
            cwd=REPOS[side],
            capture_output=True,
            text=True,
            env={**os.environ, "PYTHONPATH": str(REPOS[side])},
        )
        wall = time.perf_counter() - t0
        log = p.stdout + p.stderr
        (B / "logs" / f"rerun_{label}_{side}_r{rep}.log").write_text(log)
        dest = B / "out" / f"rerun_{label}_{side}"
        shutil.rmtree(dest, ignore_errors=True)
        if p.returncode == 0:
            shutil.copytree("/tmp/halo-bake", dest)
        rec = {
            "label": label,
            "side": side,
            "rep": rep,
            "ok": p.returncode == 0,
            "wall": round(wall, 2),
            "stages": stage_times(log),
        }
        if side == order[-1]:
            c = subprocess.run(
                [
                    "python",
                    "-I",
                    str(B / "scripts/compare.py"),
                    str(B / "out" / f"rerun_{label}_base"),
                    str(B / "out" / f"rerun_{label}_ours"),
                ],
                capture_output=True,
                text=True,
            )
            rec["identical"] = c.returncode == 0 and "metadata keys differing: ['created_at']" in c.stdout
            rec["compare"] = (c.stdout.strip().splitlines() or c.stderr.strip().splitlines() or [""])[-1]
        with out_jsonl.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        print(json.dumps(rec), flush=True)
