---
title: Variables and quoting
kind: step
step: 1
tags: [variable, quote, echo, expansion, default, printf]
source: https://www.gnu.org/software/bash/manual/html_node/Quoting.html
---

No spaces around `=`. Always double-quote `"$var"`, or it splits on spaces. Single quotes stop expansion. Integers only: use `$(( ))`.

```bash
name="green tea"
printf '%s\n' "$name" '$name'
qty=4
echo "$((qty * 2)) $((7 / 2)) ${#name} ${name^^}"
echo "${missing:-default} ${name/green/black} ${name%% *}"
```

```output
green tea
$name
8 3 9 GREEN TEA
default black tea green
```
