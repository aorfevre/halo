# Measurements

Every run happened on a Google Cloud c2d-standard-16 VM (16 vCPU AMD EPYC, x86, idle, no GPU), inside the public image
`public.ecr.aws/whitecircle/halo:hopper-1.3.0`.

- Base: `bfb90aa2`. Ours: the code in this branch.
- Each configuration ran on both sides in alternating order, with a cold `datasets` cache.
- Each pair of outputs was diffed with `compare.py`.

| File | What it holds |
|---|---|
| `rerun_<label>.jsonl` | The manifest's exact `run.command`, from `rerun_ab.py`. `uc_full` is the headline: all 207,865 rows of UltraChat 200K `train_sft`, 3 repeats. `uc20k` is `train_sft[:20000]`, 5 repeats. |
| `deep_results.jsonl`, `deep_summary.md` | 9 configurations × 5 repeats from `deep.py` + `bake.sh`: chat and text, gigatoken and hf tokenizer, 1, 8 and 14 processes, packed and unpacked. The data is the first 20,000 rows of UltraChat 200K `train_sft` and FineWeb `sample-10BT`, from `make_subsets.py`. |
| `startup_ab.txt` | The SFT training-startup data preparation (`coordinated_map_and_filter`), from `startup.py`: seconds, row count and output digest. |

Each line of a `.jsonl` file is one run. Fields:

- `wall`: seconds for the whole process, Python startup included.
- `stages`: Halo's own stage timings, parsed from its logs.
- `identical`: whether the run's output equals the other side's. Only `created_at` may differ.
