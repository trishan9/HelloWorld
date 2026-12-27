---
title: Arrays and associative arrays
kind: step
step: 4
tags: [array, declare, associative, index, append]
source: https://www.gnu.org/software/bash/manual/html_node/Arrays.html
---

Always expand as `"${a[@]}"` with quotes, so items with spaces survive. `declare -A` makes a dictionary.

```bash
files=("a.txt" "b c.txt")
files+=("d.txt")
echo "${#files[@]} ${files[1]} ${files[-1]}"
printf '<%s>' "${files[@]:0:2}"; echo
declare -A age=([ana]=30)
age[bo]=25
for k in $(printf '%s\n' "${!age[@]}" | sort); do echo "$k=${age[$k]}"; done
[[ -v age[zed] ]] || echo "no zed"
```

```output
3 b c.txt d.txt
<a.txt><b c.txt>
ana=30
bo=25
no zed
```
