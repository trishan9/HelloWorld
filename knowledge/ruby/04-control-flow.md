---
title: Conditions and pattern matching
kind: step
step: 4
tags: [if, unless, case, in, while, pattern, matching]
source: https://docs.ruby-lang.org/en/3.4/syntax/pattern_matching_rdoc.html
---

`case/when` compares values; `case/in` matches structure and binds names. `unless` means `if not`.

```ruby
def describe(event)
  case event
  in { type: "move", x:, y: } then "move to #{x},#{y}"
  in [first, *rest] then "#{first} then #{rest.size} more"
  in Integer => n if n > 9 then "big #{n}"
  else "unknown"
  end
end
puts describe({ type: "move", x: 1, y: 2 }), describe([5, 6]), describe(12), describe(nil)
puts "small" unless 3 > 5
```

```output
move to 1,2
5 then 1 more
big 12
unknown
small
```
