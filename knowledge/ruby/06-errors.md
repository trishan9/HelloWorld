---
title: Raise and rescue errors
kind: step
step: 6
tags: [raise, rescue, ensure, exception, begin, retry]
source: https://docs.ruby-lang.org/en/3.4/syntax/exceptions_rdoc.html
---

Make your errors subclasses of `StandardError`. Always name the class you rescue. `ensure` always runs.

```ruby
class ConfigError < StandardError; end

def port(text)
  Integer(text)
rescue ArgumentError
  raise ConfigError, "bad port: #{text}"
ensure
  puts "checked #{text}"
end

puts port("80")
begin
  port("x")
rescue ConfigError => e
  puts "#{e.class}: #{e.message}"
end
```

```output
checked 80
80
checked x
ConfigError: bad port: x
```
