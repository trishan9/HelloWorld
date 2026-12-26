def justify(text, width):
    lines, row = [], []
    for word in text.split():
        if row and len(" ".join(row)) + 1 + len(word) > width:
            lines.append(row)
            row = []
        row.append(word)
    out = []
    for words in lines:
        gaps = len(words) - 1
        if gaps == 0:
            out.append(words[0])
            continue
        size, extra = divmod(width - sum(map(len, words)), gaps)
        line = words[0]
        for i, word in enumerate(words[1:]):
            line += " " * (size + (i < extra)) + word
        out.append(line)
    return out + ([" ".join(row)] if row else [])
