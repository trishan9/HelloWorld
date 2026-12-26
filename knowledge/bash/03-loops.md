---
title: Loops and reading lines
kind: step
step: 3
tags: [for, while, read, loop, glob, seq, line]
source: https://mywiki.wooledge.org/BashFAQ/001
---

Read lines with `while IFS= read -r line`. Never loop over `$(ls)`; use a glob. A `while` after a pipe runs in a subshell, so feed it with `< <(...)` to keep variables.

```bash
for f in one "two words"; do echo "[$f]"; done
for ((i = 0; i < 3; i++)); do printf '%d ' "$i"; done
echo
count=0
while IFS= read -r line; do
  count=$((count + 1))
  echo "$count:$line"
done < <(printf 'a b\nc\n')
echo "total $count"
```

```output
[one]
[two words]
0 1 2 
1:a b
2:c
total 2
```
