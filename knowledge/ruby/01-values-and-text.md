---
title: Variables, strings and symbols
kind: step
step: 1
tags: [puts, string, symbol, interpolation, integer]
source: https://docs.ruby-lang.org/en/3.4/String.html
---

Everything is an object. Interpolation needs double quotes. Only `nil` and `false` are falsy; `0` and `""` are truthy.

```ruby
name, qty = "tea", 4
puts "#{qty} x #{name} = #{format('%.2f', 3.5 * qty)}"
puts 7 / 2, 7 / 2.0, 7 % 2
puts name.upcase, name.length, :ok.inspect
puts (0 ? "truthy" : "falsy")
```

```output
4 x tea = 14.00
3
3.5
1
TEA
3
:ok
truthy
```
