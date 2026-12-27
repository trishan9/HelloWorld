---
title: Test conditions
kind: step
step: 2
tags: [if, test, string, file, compare, case, regex]
source: https://www.gnu.org/software/bash/manual/html_node/Bash-Conditional-Expressions.html
---

Use `[[ ]]` for text and files, `(( ))` for numbers. Spaces inside the brackets are required. `if` can test any command's exit status.

```bash
n=7 file=/tmp/x
if (( n > 5 )); then echo big; fi
[[ -e $file ]] || echo "no file"
[[ report.txt == *.txt && $n =~ ^[0-9]+$ ]] && echo match
if echo hello | grep -q ell; then echo found; fi
case $n in
  [0-5]) echo low ;;
  *) echo high ;;
esac
```

```output
big
no file
match
found
high
```
