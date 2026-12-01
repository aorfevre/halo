# Halo bakes SFT datasets faster by dropping rejected rows and masking completions without per-row Python copies

Team lead: @aorfevre · Track: `opt-hf` · Category: `data-processing` · Model: `Qwen/Qwen3-0.6B` · Base: `whitecircle/halo@bfb90aa2`

## What we did and why

`prepare-dataset` bakes an SFT dataset offline: it tokenizes, drops rejected rows, masks everything but the assistant
completions, and packs. Only tokenizing does real work, but the two passes after it cost as much again:

- **Filter.** Halo dropped empty or fully masked rows with a per-row `filter`. The `datasets` library copied every
  column of every row (`input_ids`, `attention_mask` and the rest) from Arrow into Python lists to ask one question:
  is the list empty? With one process this took longer than tokenizing.
- **Completion mask.** The label bake ran a per-row `map` that built a PyTorch tensor for each row, called the batch
  masking function, then turned the result back into a list. It also copied every column into Python and back.

Baking UltraChat with one process, those two passes took 33 of the bake's 47 seconds. Baking the full
UltraChat 200K with 8 processes, they took 56 of its 93 seconds.

## Method

Both passes now read only what they need, in a format that costs no per-value Python copy. The output is
byte-identical to the base commit.

1. **Filter on Arrow batches** (`halo/data/pipeline/rejected_rows.py: is_valid_batch`,
   `halo/data/pipeline/coordinated_map.py: coordinated_filter_rejected_rows`). The batched filter reads the split as
   Arrow. A row is kept when its token list has a non-zero length and, if the row has an attention mask, the mask has
   a non-zero value. Both checks are vectorized with `pyarrow.compute` and `numpy.bincount`. A column that isn't a
   token list falls back to the original per-row predicate.
2. **Mask completions in a batched NumPy map** (`halo/data/preprocessed/tokenization.py: _bake_labels`,
   `coordinated_map.py: coordinated_column_map`). The map reads only `input_ids`, as NumPy. Columns it doesn't read
   are carried over as Arrow. Each row's labels come from the same span rule as the runtime collator
   (`resolve_spans_or_warn` + `build_span_labels`), applied to the list itself with no tensor per row.
3. **Format preserved.** `_in_format` runs the operation in Arrow or NumPy format and then restores the caller's
   format, including a column selection, so callers see no difference.

The change touches 3 source files (+138/−33 lines, mostly docstrings and the two helpers). Halo's map-cache key and
coordination (`coordinated_map` / `coordinated_filter`) are reused unchanged. The bake runs at training startup too,
for datasets that weren't prepared offline, so startup gets faster as well.

### Correctness

- **Byte identity.** In every A/B run we compared the baked Arrow tables and `metadata.json` with the base. They were
  identical apart from `created_at`.
- Tests that fail when the rule breaks. We added tests under `tests/cpu/data/`:
  - `is_valid_batch` against the per-row predicate on int32, int64, uint32 and sliced arrays, plus the fallback for
    other fields;
  - format and column selection kept with 1 and 2 processes;
  - unread columns kept by the NumPy map;
  - a seeded fuzz test: 500 random rows each for both span policies, with and without image tokens, where offline
    labels must equal the tensor rule.

  Each test was checked to fail when its logic is broken on purpose. Halo's CPU data suite has the same failure set
  on base and ours; the failures are macOS-only fork and faiss issues.

## Results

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

## Reproduce

The judged command uses only flags that exist on the base commit. It downloads public data (UltraChat 200K) and the
public Qwen3-0.6B tokenizer. Run it in bash, from the repo root, inside the public Halo image:

```bash
python scripts/before_training/prepare_dataset.py --input 'HuggingFaceH4/ultrachat_200k@train_sft' --output /tmp/halo-bake --overwrite --model_name_or_path Qwen/Qwen3-0.6B --max_length 4096 --num_proc 8 --tokenizer_backend gigatoken --pack_sequences --mode chat --conversation_field messages --train_on_completions_only --assistant_message_template $'<|im_start|>assistant\n'
```

To compare, run it on `bfb90aa2` and on this branch, then diff the two outputs: only `created_at` differs. The
benchmark harness we used is in `competition/results/` (`rerun_ab.py`, `compare.py`), with every raw measurement.

## Limits

- The change speeds up the CPU bake, not GPU training steps. It saves time once per dataset bake, or at training
  startup when the dataset isn't prepared offline.
- With many processes the gain is smaller: tokenizing (unchanged) and per-pass process-pool overhead dominate.
- Tokenizing and packing are unchanged. We tried faster tokenization and rejected it: the gigatoken backend is already
  near its floor, and Jinja chat-template rendering dominates the rest.
- Measured on CPU (16-vCPU AMD EPYC, Google Cloud c2d-standard-16) inside the public Halo image, not on a GPU node.
  The change runs no GPU code.
- The pack stage (code unchanged) is 1.6 s slower at full scale, probably because of a different output chunk
  layout. That isn't investigated yet.
- Vision (VLM) bakes go through the same functions and are covered by the fuzz test, but weren't benchmarked.

## Third-party materials

- Data: [HuggingFaceH4/ultrachat_200k](https://huggingface.co/datasets/HuggingFaceH4/ultrachat_200k) (MIT) and
  [HuggingFaceFW/fineweb](https://huggingface.co/datasets/HuggingFaceFW/fineweb) `sample-10BT` (ODC-By).
- Model tokenizer: [Qwen/Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B) (Apache-2.0).
- Libraries already in Halo: `datasets`, `pyarrow`, `numpy`. Nothing new is installed.

## Platforms used

- **Google Cloud** (not a partner platform): one c2d-standard-16 CPU VM for the clean A/B benchmarks, about 3.5 hours
  in total, deleted after each run. We used it because a laptop's measurements are too noisy.
- **No partner platform** (Modal, Baseten, Nebius, OpenRouter, Firecrawl, Lovable, White Circle) was used for this
  submission.

## Agents

Built with Claude Code (Claude Opus 5.5): profiling, implementation, tests and benchmarks. A person reviewed the work
and made the decisions.
