"""What an SFT run does before training (prepare_chat_text_split): render + tokenize + drop rejected rows. Prints seconds
and a digest of the output table."""

# ruff: noqa: T201  (a benchmark CLI: printing is its output)

import hashlib
import os
import shutil
import sys
import tempfile
import time

cache = tempfile.mkdtemp(prefix="hfc-startup-")
# The cache must be set before datasets is imported, hence the late imports.
os.environ["HF_DATASETS_CACHE"] = cache
from datasets import DatasetDict, load_from_disk  # noqa: E402
from transformers import AutoTokenizer  # noqa: E402

from halo.data.pipeline.coordinated_map import coordinated_map_and_filter  # noqa: E402
from halo.data.pipeline.text_rows import build_chat_row_processor  # noqa: E402
from halo.data.turn_markers import resolve_eos_token_ids  # noqa: E402

ds = load_from_disk(sys.argv[1])["train"]
num_proc = int(sys.argv[2])
ds = DatasetDict({"train": ds, "test": ds.select(range(200))})
tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-0.6B")
eos = resolve_eos_token_ids(tok)
t = time.perf_counter()
out = coordinated_map_and_filter(
    ds,
    build_chat_row_processor(tokenizer=tok, max_length=4096, eos_token_ids=eos, conversation_field="messages"),
    remove_columns=sorted(ds["train"].column_names),
    desc="startup",
    cache_key_extras={"eos": sorted(eos)},
    num_proc=num_proc,
)
secs = time.perf_counter() - t
digest = hashlib.md5(
    b"".join(out[s].with_format("arrow")[:].to_pandas().to_json().encode() for s in ("train", "test"))
).hexdigest()[:12]
print(f"RESULT secs={secs:.2f} rows={len(out['train'])} digest={digest}")
shutil.rmtree(cache, ignore_errors=True)
