---
title: Classes, modules and Data
kind: step
step: 5
tags: [class, module, attr_reader, initialize, include, Data, struct]
source: https://docs.ruby-lang.org/en/3.4/Data.html
---

`@name` is an instance variable, private unless exposed with `attr_reader`. The last expression is returned. `Data.define` makes an immutable value class.

```ruby
module Loud
  def shout = "#{name.upcase}!"
end
class User
  include Loud
  attr_reader :name
  def initialize(name)
    @name = name
  end
  def to_s = "User(#{name})"
end
Point = Data.define(:x, :y)
puts User.new("ana").shout, User.new("bo")
pt = Point.new(x: 1, y: 2)
p pt.with(y: 5), pt == Point.new(1, 2)
```

```output
ANA!
User(bo)
#<data Point x=1, y=5>
true
```
