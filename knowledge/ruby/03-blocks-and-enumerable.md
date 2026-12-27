---
title: Blocks, map, select and reduce
kind: step
step: 3
tags: [block, each, map, select, reduce, yield, proc, enumerable]
source: https://docs.ruby-lang.org/en/3.4/Enumerable.html
---

Pass behaviour with `{ |x| ... }` or `do ... end`. A method runs its block with `yield`.

```ruby
nums = [1, 2, 3, 4]
p nums.map { |n| n * n }, nums.select(&:even?), nums.sum, nums.reduce(:*)
p nums.each_slice(2).to_a, %w[a b a].tally
def twice
  yield 1
  yield 2
end
twice { |n| puts "call #{n}" }
```

```output
[1, 4, 9, 16]
[2, 4]
10
24
[[1, 2], [3, 4]]
{"a" => 2, "b" => 1}
call 1
call 2
```
