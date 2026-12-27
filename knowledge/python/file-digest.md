---
title: Hash a file with hashlib.file_digest
kind: api
since: '3.11'
tags: [hashlib, file_digest, sha256, checksum, hash, file, hexdigest]
source: https://docs.python.org/3/library/hashlib.html#hashlib.file_digest
---

Pass a file opened in binary mode and an algorithm name. It reads in chunks, so large files are fine. It returns a hash object.

```python
import hashlib
from pathlib import Path

Path("/tmp/f.txt").write_bytes(b"hello")
with open("/tmp/f.txt", "rb") as f:
    print(hashlib.file_digest(f, "sha256").hexdigest()[:16])
```

```output
2cf24dba5fb0a30e
```
