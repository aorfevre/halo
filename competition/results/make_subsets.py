"""Write small local subsets of UltraChat 200K (chat) and FineWeb sample-10BT (text) for profiling."""

# ruff: noqa: T201  (a benchmark CLI: printing is its output)

import sys

from datasets import Dataset, DatasetDict, load_dataset

n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
root = sys.argv[2]
uc = load_dataset("HuggingFaceH4/ultrachat_200k", split="train_sft", streaming=True)
rows = [{"messages": r["messages"]} for _, r in zip(range(n), uc, strict=False)]
DatasetDict({"train": Dataset.from_list(rows)}).save_to_disk(f"{root}/ultrachat_{n}")
fw = load_dataset("HuggingFaceFW/fineweb", name="sample-10BT", split="train", streaming=True)
rows = [{"text": r["text"]} for _, r in zip(range(n), fw, strict=False)]
DatasetDict({"train": Dataset.from_list(rows)}).save_to_disk(f"{root}/fineweb_{n}")
print("done")
