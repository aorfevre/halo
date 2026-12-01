"""Deep A/B: every config, N repeats per side alternating base/ours, cold cache; per-stage times + identity checks."""

# ruff: noqa: T201  (a benchmark CLI: printing is its output)

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

B = Path(os.environ["BENCH_ROOT"])
REPOS = {"base": Path(os.environ.get("BASE_REPO", B / "halo-base")), "ours": Path(os.environ["OURS_REPO"])}
PY = os.environ.get("PYTHON", str(B / ".venv/bin/python"))
CONFIGS = [  # name, dataset, mode, backend, num_proc, pack
    ("uc_giga_np1", "ultrachat_20000", "chat", "gigatoken", 1, 1),
    ("uc_giga_np8", "ultrachat_20000", "chat", "gigatoken", 8, 1),
    ("uc_hf_np1", "ultrachat_20000", "chat", "hf", 1, 1),
    ("uc_giga_np1_unpacked", "ultrachat_20000", "chat", "gigatoken", 1, 0),
    ("fw_giga_np1", "fineweb_20000", "text", "gigatoken", 1, 1),
    ("fw_giga_np8", "fineweb_20000", "text", "gigatoken", 8, 1),
    ("fw_hf_np1", "fineweb_20000", "text", "hf", 1, 1),
    ("uc_giga_np14", "ultrachat_20000", "chat", "gigatoken", 14, 1),
    ("fw_giga_np14", "fineweb_20000", "text", "gigatoken", 14, 1),
]
STAGE = re.compile(r"(\d\d:\d\d:\d\d),(\d+) INFO \[(.+?)\] Main \(rank 0\)(\.\.\.| completed)")
repeats = int(sys.argv[1]) if len(sys.argv) > 1 else 3
only = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
CONFIGS = [c for c in CONFIGS if only is None or c[0] in only]
results_path = B / "logs" / "deep_results.jsonl"
results_path.unlink(missing_ok=True)


def stage_times(log: Path) -> dict[str, float]:
    starts, out = {}, {}
    for h, ms, label, kind in STAGE.findall(log.read_text(errors="ignore")):
        hh, mm, ss = map(int, h.split(":"))
        t = hh * 3600 + mm * 60 + ss + int(ms) / 1000
        key = re.sub(r" (train|test)$", "", label.split("(")[-1].rstrip(")")) if "(" in label else label
        if kind == "...":
            starts[key] = t
        else:
            out[key] = round(out.get(key, 0) + t - starts.pop(key), 3)
    return out


for rep in range(repeats):
    for name, data, mode, backend, np_, pack in CONFIGS:
        order = ["base", "ours"] if rep % 2 == 0 else ["ours", "base"]
        for side in order:
            run = f"deep_{name}_{side}_r{rep}"
            env = {**os.environ, "HALO_REPO": str(REPOS[side]), "PACK": str(pack)}
            t0 = time.perf_counter()
            proc = subprocess.run(
                ["bash", str(B / "scripts/bake.sh"), run, str(B / "data" / data), mode, backend, str(np_)],
                env=env,
                capture_output=True,
                text=True,
            )
            wall = time.perf_counter() - t0
            ok = "rc=0" in proc.stdout
            rec = {
                "config": name,
                "side": side,
                "rep": rep,
                "ok": ok,
                "wall": round(wall, 2),
                "stages": stage_times(B / "logs" / f"{run}.log"),
            }
            if side == order[-1]:
                cmp = subprocess.run(
                    [
                        PY,
                        "-I",
                        str(B / "scripts/compare.py"),
                        str(B / "out" / f"deep_{name}_base_r{rep}"),
                        str(B / "out" / f"deep_{name}_ours_r{rep}"),
                    ],
                    capture_output=True,
                    text=True,
                )
                rec["identical"] = cmp.returncode == 0 and "metadata keys differing: ['created_at']" in cmp.stdout
                rec["compare"] = (cmp.stdout.strip().splitlines() or cmp.stderr.strip().splitlines() or [""])[-1]
            with results_path.open("a") as f:
                f.write(json.dumps(rec) + "\n")
            print(json.dumps(rec), flush=True)
