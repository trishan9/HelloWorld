---
title: Arrays and hashes
kind: step
step: 2
tags: [array, hash, fetch, sort_by, push, key]
source: https://docs.ruby-lang.org/en/3.4/Hash.html
---

`hash[key]` gives `nil` when missing; `fetch` raises or uses a default. Create nested defaults with a block, not a shared object.

```ruby
scores = { ana: 9, bo: 7 }
scores[:cy] = 8
p scores[:zed], scores.fetch(:zed, 0)
p scores.sort_by { |name, s| [-s, name] }.first
groups = Hash.new { |h, k| h[k] = [] }
%w[a bb cc].each { |w| groups[w.size] << w }
p groups, [3, 1, 2].sort, [1, 2, 3, 4][1..2]
```

```output
nil
0
[:ana, 9]
{1 => ["a"], 2 => ["bb", "cc"]}
[1, 2, 3]
[2, 3]
```
