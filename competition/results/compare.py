"""Compare two baked datasets: every split's Arrow table and metadata.json (minus volatile keys)."""

# ruff: noqa: T201  (a benchmark CLI: printing is its output)

import json
import sys
from pathlib import Path

from datasets import load_from_disk

a, b = sys.argv[1], sys.argv[2]
da, db = load_from_disk(a), load_from_disk(b)
assert set(da) == set(db), (list(da), list(db))
for split in da:
    ta, tb = da[split].with_format("arrow")[:], db[split].with_format("arrow")[:]
    assert ta.schema == tb.schema, (ta.schema, tb.schema)
    assert ta.equals(tb), f"{split}: tables differ"
ma, mb = (json.loads(Path(p, "metadata.json").read_text()) for p in (a, b))
diff = {k for k in set(ma) | set(mb) if ma.get(k) != mb.get(k)}
print(
    f"identical rows: {', '.join(f'{s}={len(da[s])}' for s in da)}; metadata keys differing: {sorted(diff) or 'none'}"
)
