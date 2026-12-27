def parse_line(line):
    fields, i = [], 0
    while True:
        if line[i : i + 1] == '"':
            i += 1
            value = ""
            while True:
                end = line.find('"', i)
                if end < 0:
                    raise ValueError("unclosed quote")
                value += line[i:end]
                i = end + 1
                if line[i : i + 1] != '"':
                    break
                value += '"'
                i += 1
            if i < len(line) and line[i] != ",":
                raise ValueError("text after quote")
        else:
            end = line.find(",", i)
            end = len(line) if end < 0 else end
            value, i = line[i:end], end
        fields.append(value)
        if i >= len(line):
            return fields
        i += 1
