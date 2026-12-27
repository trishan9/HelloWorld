---
title: Fail early and clean up
kind: step
step: 6
tags: [set, -euo, pipefail, trap, exit, error, cleanup, mktemp]
source: https://www.gnu.org/software/bash/manual/html_node/The-Set-Builtin.html
---

Start scripts with `set -euo pipefail`: stop on errors, on unset variables, and when any part of a pipe fails. Clean up in a `trap`. Send errors to stderr with `>&2`.

```bash
set -euo pipefail
tmp=$(mktemp)
trap 'rm -f "$tmp"; echo cleaned' EXIT
echo data > "$tmp"
cat "$tmp"
if ! grep -q missing "$tmp"; then echo "not found"; fi
status=0
false | true || status=$?
echo "pipe status $status"
```

```output
data
not found
pipe status 1
cleaned
```
