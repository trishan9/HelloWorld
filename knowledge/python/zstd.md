---
title: Zstandard compression in the standard library
kind: api
since: '3.14'
tags: [compression, zstd, compress, decompress, zstandard, level, ZstdError]
source: https://docs.python.org/3/library/compression.zstd.html
---

Import from the `compression` package. `compress(data, level=3)` and `decompress(data)` work on `bytes`; bad input raises `zstd.ZstdError`. `zstd.open(path, "wt")` works like `gzip.open`.

```python
from compression import zstd

data = b"hello " * 1000
packed = zstd.compress(data, level=10)
print(len(data), len(packed) < 100, zstd.decompress(packed) == data)
try:
    zstd.decompress(b"not zstd data")
except zstd.ZstdError:
    print("ZstdError")
with zstd.open("/tmp/a.zst", "wt") as f:
    f.write("line\n")
with zstd.open("/tmp/a.zst", "rt") as f:
    print(f.read().strip())
```

```output
6000 True True
ZstdError
line
```
