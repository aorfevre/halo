# Submission

<!-- One page at most. This file says in words what submission.yaml says in fields, so keep the two in step:
update this file in the same commit as the manifest, and state no number here that the manifest does not hold. -->

## Track

- Track: opt-hf
- Model: Qwen/Qwen3-0.6B
- Category (optimization tracks): data-processing
- Best-use tracks: none
- Team lead: @aorfevre
- Branch of the public fork that holds the final code: work

## What changed and why

`prepare-dataset` spent as long after tokenizing as on tokenizing itself. The same bake also runs at SFT startup.
The rejected-row filter and the completion-label map both ran per row. For each row, `datasets` copied every column
from Arrow into Python lists, and the label map also built a torch tensor. The filter now decides on Arrow batches
with `pyarrow.compute`, from list lengths and mask values. The label map is now a batched map that reads only
`input_ids`, as NumPy, and applies the collator's span rule to the list itself. Three files changed, +138/−33:
`halo/data/pipeline/rejected_rows.py`, `halo/data/pipeline/coordinated_map.py` and
`halo/data/preprocessed/tokenization.py`. The baked output is byte-identical to the base commit; only `created_at`
in the metadata differs.

## Result

**Headline:** baking the full UltraChat 200K `train_sft` split takes 110.23 s on the base commit and 81.99 s
with this change, 1.34× faster. That is `prepare-dataset` wall-clock time; lower is better. The bake stages alone
went from 93.18 s to 64.83 s.

- **Machine:** Google Cloud c2d-standard-16 (16 vCPU AMD EPYC, no GPU), inside the public image
  `public.ecr.aws/whitecircle/halo:hopper-1.3.0`. The change is CPU-only.
- **Command:** the exact `run.command`. 207,865 conversations, 60,722 packed rows, Qwen3-0.6B tokenizer, gigatoken
  backend, max length 4096, completion-only labels, 8 processes.
- **Repeats:** median of 3 runs per side, alternating base and ours, with a cold cache. All 3 output pairs are
  byte-identical.

Per stage, full UltraChat 200K:

| Stage | Base | Ours |
|---|---|---|
| Filter | 17.21 s | 0.81 s |
| Completion mask | 38.53 s | 24.93 s |
| Tokenize (code unchanged) | 25.02 s | 25.10 s |
| Pack (code unchanged, but slower) | 12.39 s | 13.99 s |

The same command on `train_sft[:20000]`, median of 5 runs:

| Measure | Base | Ours |
|---|---|---|
| Wall | 31.16 s | 28.16 s |
| Bake stages | 14.62 s | 11.94 s |
| Filter | 2.10 s | 0.42 s |
| Mask | 5.91 s | 4.43 s |
| Tokenize (slower) | 5.30 s | 5.74 s |
| Pack | 1.34 s | 1.35 s |

Other measured points, base then ours, medians of 5 runs on 20,000-row subsets:

| Data, tokenizer, processes | Wall | Bake stages |
|---|---|---|
| Chat, gigatoken, 1 process | 62.04 → 37.02 s | 46.64 → 21.67 s |
| Chat, gigatoken, 1 process, unpacked | 60.29 → 34.95 s | 45.63 → 20.03 s |
| Chat, hf, 1 process | 102.64 → 77.71 s | 88.36 → 63.42 s |
| Chat, gigatoken, 8 processes | 29.64 → 26.62 s | 14.43 → 11.36 s |
| Chat, gigatoken, 14 processes | 30.16 → 27.37 s | 14.93 → 12.07 s |
| FineWeb text, gigatoken, 1 process | 25.90 → 18.64 s | 12.58 → 5.30 s |
| FineWeb text, hf, 1 process | 50.29 → 43.32 s | 37.50 → 30.35 s |
| FineWeb text, gigatoken, 8 processes | 19.85 → 18.85 s | 6.29 → 5.26 s |
| FineWeb text, gigatoken, 14 processes | 20.94 → 19.91 s | 7.36 → 6.38 s |

SFT startup data preparation, chat, hf tokenizer:

| Processes | Base → ours |
|---|---|
| 1 | 69.52 → 56.75 s |
| 8 | 15.04 → 13.36 s |
| 14 | 14.83 → 13.19 s |

Every raw run is in `competition/results/`.

## How to reproduce

```bash
python scripts/before_training/prepare_dataset.py --input 'HuggingFaceH4/ultrachat_200k@train_sft' --output /tmp/halo-bake --overwrite --model_name_or_path Qwen/Qwen3-0.6B --max_length 4096 --num_proc 8 --tokenizer_backend gigatoken --pack_sequences --mode chat --conversation_field messages --train_on_completions_only --assistant_message_template $'<|im_start|>assistant\n'
```

- Run it from the repo root, in bash (the command uses `$'...'`).
- It needs no GPU; `gpus: 1` is just the node the rerun gets. One run takes about 2 minutes on 16 vCPU, after a
  one-time download of about 1 GB.
- `run.hardware` is left empty, because it accepts only GPU types and we measured on CPU. We have asked the organizers
  which value to use.
- `competition/results/compare.py <base_out> <ours_out>` checks byte identity.

## What it builds on

Nothing beyond Halo and the libraries it already ships (`datasets`, `pyarrow`, `numpy`).

## Limits

- It speeds up the offline bake, and the same bake at SFT startup, not GPU steps.
- With 8 or more processes the gain shrinks to 1.15–1.27× on the bake stages, because tokenizing (unchanged) and
  per-pass process-pool overhead dominate.
- The pack stage (code unchanged) is 1.6 s slower at full scale, probably because the batched label map writes its
  output in a different chunk layout. That isn't investigated yet.
- VLM bakes share the code and the fuzz test, but weren't benchmarked.

## Acknowledgment

<!-- Filled once per participant, after reading the Competition Terms and the README of this branch. -->

- Rules read and accepted by: @aorfevre, 2026-12-01
